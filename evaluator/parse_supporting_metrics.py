"""Parse supporting metrics (token usage, API cost, tool-call counts) for one trajectory.

Token/cost figures are read from the Hermes session store (``hermes_home/state.db``),
which is the authoritative source. The rendered ``<stage>_stdout.log`` does NOT print
token or USD usage, and the legacy ``sessions/sessions.json`` gateway-routing mirror only
holds zeroed placeholders — scraping either yields ``null``/``0``. When ``state.db`` is
unavailable the parser falls back to scraping the stage logs (and, as a last resort,
estimating cost from token counts with the frozen price table below).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import shutil
import sqlite3
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Harga OpenRouter (USD per 1M tokens) sesuai tanggal experiment freeze.
# Dipakai HANYA sebagai fallback jika token terbaca tetapi biaya USD tidak tercatat.
FALLBACK_PRICING_PER_1M: dict[str, tuple[float, float]] = {
    # "model_slug": (input_usd_per_1m, output_usd_per_1m)
    "claude-sonnet-5.5": (3.00, 15.00),
    "gpt-5.6-terra": (2.50, 10.00),
    "deepseek-v4-pro-0813": (0.55, 2.19),
    "gemini-3.8-flash": (0.15, 0.60),
    "glm-5.3": (0.50, 2.00),
}

# Pola regex untuk menangkap metrik dari stdout/stderr Hermes (fallback saja).
RE_ANSI = re.compile(r"\x1b\[[0-9;]*[a-zA-Z]")
RE_SESSION = re.compile(r"^[ \t]*Session:[ \t]+([A-Za-z0-9_-]+)[ \t]*$", re.MULTILINE)
RE_INPUT_TOKENS = re.compile(
    r"(?:input|prompt)[_\s-]*tokens?\s*[:=]\s*([\d,]+)", re.IGNORECASE
)
RE_OUTPUT_TOKENS = re.compile(
    r"(?:output|completion)[_\s-]*tokens?\s*[:=]\s*([\d,]+)", re.IGNORECASE
)
RE_COST_USD = re.compile(
    r"(?:total[_\s-]*)?cost\s*[:=]\s*\$?\s*([\d]+(?:\.[\d]+)?)", re.IGNORECASE
)
RE_TOOL_CALL_LINE = re.compile(
    r"(?:calling tool|tool[_\s-]*call|executing tool|▶|🔧)\s*[:\-]?\s*([a-zA-Z0-9_.-]+)",
    re.IGNORECASE,
)
RE_FAILED_TOOL = re.compile(
    r"(?:tool[_\s-]*error|tool[_\s-]*failed|command failed|exit code\s*[1-9]\d*|traceback \(most recent call last\))",
    re.IGNORECASE,
)
RE_BUILD_ATTEMPT = re.compile(
    r"(?:npm\s+run\s+build|vite\s+build|\btsc\b|blender\s+--background)",
    re.IGNORECASE,
)

# Toleransi pencocokan stage -> session berdasarkan selisih waktu mulai (detik).
# Hermes butuh waktu boot sebelum membuat baris sesi, jadi selisihnya bisa puluhan detik.
STAGE_SESSION_MATCH_TOLERANCE_SEC = 1200.0

_SESSION_USAGE_COLUMNS = (
    "id",
    "source",
    "model",
    "billing_provider",
    "billing_base_url",
    "started_at",
    "ended_at",
    "message_count",
    "tool_call_count",
    "api_call_count",
    "input_tokens",
    "output_tokens",
    "cache_read_tokens",
    "cache_write_tokens",
    "reasoning_tokens",
    "estimated_cost_usd",
    "actual_cost_usd",
    "cost_status",
    "cost_source",
    "cwd",
)


def _to_int(num_str: str) -> int:
    return int(num_str.replace(",", "").strip())


def _num(value: Any) -> float | None:
    return value if isinstance(value, (int, float)) and math.isfinite(value) else None


# --------------------------------------------------------------------------- #
# Sumber utama: Hermes state.db (SQLite)
# --------------------------------------------------------------------------- #
def _connect_state_db(state_db: Path) -> sqlite3.Connection | None:
    """Buka state.db read-only. Bila terkunci/WAL bermasalah, salin ke temp lalu buka."""
    if not state_db.exists():
        return None

    # 1) Read-only langsung (tetap bisa membaca WAL yang belum di-checkpoint).
    try:
        con = sqlite3.connect(f"file:{state_db}?mode=ro", uri=True, timeout=10)
        con.row_factory = sqlite3.Row
        con.execute("SELECT 1 FROM sessions LIMIT 1")
        return con
    except sqlite3.Error:
        pass

    # 2) Fallback: snapshot db + -wal + -shm ke direktori temp, lalu buka normal.
    try:
        tmp_dir = Path(tempfile.mkdtemp(prefix="hermes_state_"))
        for suffix in ("", "-wal", "-shm"):
            src = Path(str(state_db) + suffix)
            if src.exists():
                shutil.copy2(src, tmp_dir / (state_db.name + suffix))
        con = sqlite3.connect(str(tmp_dir / state_db.name))
        con.row_factory = sqlite3.Row
        con.execute("SELECT 1 FROM sessions LIMIT 1")
        return con
    except (OSError, sqlite3.Error):
        return None


def _read_hermes_sessions(hermes_home: Path) -> list[dict[str, Any]]:
    """Kembalikan semua baris tabel ``sessions`` (satu baris per panggilan hermes)."""
    con = _connect_state_db(hermes_home / "state.db")
    if con is None:
        return []
    try:
        available = {r["name"] for r in con.execute("PRAGMA table_info(sessions)")}
        cols = ", ".join(column for column in _SESSION_USAGE_COLUMNS if column in available)
        if "id" not in available:
            return []
        rows = con.execute(f"SELECT {cols} FROM sessions").fetchall()
        return [dict(r) for r in rows]
    except sqlite3.Error:
        return []
    finally:
        con.close()


def _parse_iso_epoch(value: Any) -> float | None:
    if not isinstance(value, str) or not value:
        return None
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        return None
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.timestamp()


def _match_stage_sessions(
    sessions: list[dict[str, Any]],
    stages: dict[str, Any],
    tolerance_sec: float = STAGE_SESSION_MATCH_TOLERANCE_SEC,
) -> dict[str, dict[str, Any]]:
    """Petakan nama stage -> baris sesi dengan mencocokkan ``started_at`` terdekat.

    Tiap stage dijalankan berurutan sebagai satu sesi Hermes tersendiri, jadi waktu
    mulai stage (``started_at_utc`` di metadata.json) adalah pasangan terdekat dari
    ``sessions.started_at``. Pencocokan greedy satu-ke-satu agar tidak dobel.
    """
    matched: dict[str, dict[str, Any]] = {}
    used: set[int] = set()

    stage_times: list[tuple[float, str]] = []
    for stage, stage_meta in stages.items():
        epoch = _parse_iso_epoch(stage_meta.get("started_at_utc"))
        if epoch is not None:
            stage_times.append((epoch, stage))

    for epoch, stage in sorted(stage_times):
        best_idx: int | None = None
        best_delta: float | None = None
        for idx, session in enumerate(sessions):
            if idx in used:
                continue
            started = _num(session.get("started_at"))
            if started is None:
                continue
            delta = abs(started - epoch)
            if best_delta is None or delta < best_delta:
                best_delta = delta
                best_idx = idx
        if best_idx is not None and best_delta is not None and best_delta <= tolerance_sec:
            used.add(best_idx)
            matched[stage] = sessions[best_idx]

    return matched


def _resolve_stage_sessions(
    sessions: list[dict[str, Any]], stages: dict[str, Any], logs_dir: Path
) -> dict[str, dict[str, Any]]:
    # Match exact IDs first so timestamp matching cannot take a session with a known owner.
    by_id = {s["id"]: s for s in sessions}
    matched = {}
    for stage in stages:
        path = logs_dir / f"{stage}_stdout.log"
        if path.is_file():
            ids = RE_SESSION.findall(RE_ANSI.sub("", path.read_text(encoding="utf-8", errors="replace")))
            if ids and ids[-1] in by_id:
                matched[stage] = by_id.pop(ids[-1])
    matched.update(_match_stage_sessions(list(by_id.values()), {
        stage: meta for stage, meta in stages.items() if stage not in matched
    }))
    return matched


def _session_metrics(session: dict[str, Any]) -> dict[str, Any]:
    """Normalisasi satu baris sesi menjadi metrik yang siap dikonsumsi."""
    in_tok = _num(session.get("input_tokens"))
    out_tok = _num(session.get("output_tokens"))
    cache_read = _num(session.get("cache_read_tokens"))
    cache_write = _num(session.get("cache_write_tokens"))
    reasoning = _num(session.get("reasoning_tokens"))
    tool_calls = _num(session.get("tool_call_count"))

    actual = _num(session.get("actual_cost_usd"))
    estimated = _num(session.get("estimated_cost_usd"))
    if actual is not None and actual > 0:
        cost = actual
    elif estimated is not None and estimated > 0:
        cost = estimated
    else:
        cost = None

    return {
        "input_tokens": int(in_tok) if in_tok is not None else None,
        "output_tokens": int(out_tok) if out_tok is not None else None,
        "cache_read_tokens": int(cache_read) if cache_read is not None else None,
        "cache_write_tokens": int(cache_write) if cache_write is not None else None,
        "reasoning_tokens": int(reasoning) if reasoning is not None else None,
        "api_cost_usd": round(float(cost), 6) if cost is not None else None,
        "tool_calls": int(tool_calls) if tool_calls is not None else None,
        "session_id": session.get("id"),
        "cost_status": session.get("cost_status"),
        "cost_source": session.get("cost_source"),
    }


def _aggregate_sessions(sessions: list[dict[str, Any]]) -> dict[str, Any]:
    """Total lintas-sesi untuk satu trajectory (v0 + v1 + v2)."""

    def total(key: str) -> int:
        return sum(int(_num(s.get(key)) or 0) for s in sessions)

    cost = 0.0
    cost_found = False
    for s in sessions:
        metrics = _session_metrics(s)
        if metrics["api_cost_usd"] is not None:
            cost += metrics["api_cost_usd"]
            cost_found = True

    tool_calls = total("tool_call_count")
    return {
        "input_tokens": total("input_tokens"),
        "output_tokens": total("output_tokens"),
        "cache_read_tokens": total("cache_read_tokens"),
        "cache_write_tokens": total("cache_write_tokens"),
        "reasoning_tokens": total("reasoning_tokens"),
        "api_cost_usd": round(cost, 6) if cost_found else None,
        "tool_calls": tool_calls or None,
        "failed_tool_calls": None,
        "session_count": len(sessions),
    }


# --------------------------------------------------------------------------- #
# Fallback: scraping log / JSONL (dipakai hanya bila state.db tidak ada)
# --------------------------------------------------------------------------- #
def _scan_jsonl_sessions(hermes_home: Path) -> list[dict[str, Any]]:
    """Fallback terakhir: baca file transcript ``*.jsonl`` (abaikan cache/venv)."""
    records: list[dict[str, Any]] = []
    if not hermes_home.exists():
        return records

    skip_dirs = {"cache", "installs", "venv", "site-packages", "node_modules", "lsp"}
    for path in sorted(hermes_home.rglob("*.jsonl")):
        if skip_dirs & set(path.parts):
            continue
        try:
            for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
                line = line.strip()
                if line.startswith("{"):
                    records.append(json.loads(line))
        except (OSError, ValueError):
            continue
    return records


def _extract_from_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    in_tok = 0
    out_tok = 0
    cost_usd = 0.0
    tool_calls = 0
    failed_tools = 0
    found_any_tokens = False
    found_any_cost = False

    def walk(obj: Any) -> None:
        nonlocal in_tok, out_tok, cost_usd, tool_calls, failed_tools
        nonlocal found_any_tokens, found_any_cost

        if isinstance(obj, dict):
            for k in ("input_tokens", "prompt_tokens"):
                if isinstance(obj.get(k), (int, float)):
                    in_tok += int(obj[k])
                    found_any_tokens = True
            for k in ("output_tokens", "completion_tokens"):
                if isinstance(obj.get(k), (int, float)):
                    out_tok += int(obj[k])
                    found_any_tokens = True

            for k in ("api_cost_usd", "cost_usd", "total_cost", "cost"):
                val = obj.get(k)
                if isinstance(val, (int, float)) and val > 0:
                    cost_usd += float(val)
                    found_any_cost = True

            if isinstance(obj.get("tool_calls"), list):
                tool_calls += len(obj["tool_calls"])
            if obj.get("role") == "tool" or obj.get("type") == "tool_result":
                if obj.get("is_error") or obj.get("error"):
                    failed_tools += 1

            for v in obj.values():
                if isinstance(v, (dict, list)):
                    walk(v)
        elif isinstance(obj, list):
            for item in obj:
                if isinstance(item, (dict, list)):
                    walk(item)

    walk(records)
    return {
        "input_tokens": in_tok if found_any_tokens else None,
        "output_tokens": out_tok if found_any_tokens else None,
        "api_cost_usd": round(cost_usd, 6) if found_any_cost else None,
        "tool_calls": tool_calls if tool_calls > 0 else None,
        "failed_tool_calls": failed_tools if tool_calls > 0 else None,
    }


def _estimate_cost(model_slug: str, input_tokens: int, output_tokens: int) -> float | None:
    if model_slug not in FALLBACK_PRICING_PER_1M:
        return None
    p_in, p_out = FALLBACK_PRICING_PER_1M[model_slug]
    return round(
        (input_tokens / 1_000_000.0) * p_in + (output_tokens / 1_000_000.0) * p_out,
        6,
    )


def parse_stage_logs(
    logs_dir: Path,
    stage: str,
    stage_meta: dict[str, Any],
    model_slug: str,
    session: dict[str, Any] | None = None,
) -> dict[str, Any]:
    stdout_path = logs_dir / f"{stage}_stdout.log"
    stderr_path = logs_dir / f"{stage}_stderr.log"

    text = ""
    if stdout_path.exists():
        text += stdout_path.read_text(encoding="utf-8", errors="replace") + "\n"
    if stderr_path.exists():
        text += stderr_path.read_text(encoding="utf-8", errors="replace")

    # Strip terminal formatting before matching log fields.
    text = RE_ANSI.sub("", text)

    # --- Token & biaya: prioritas state.db, log hanya fallback ---
    sess = _session_metrics(session) if session else {}

    input_tokens = sess.get("input_tokens")
    if input_tokens is None:
        in_matches = [_to_int(m) for m in RE_INPUT_TOKENS.findall(text)]
        input_tokens = in_matches[-1] if in_matches else None

    output_tokens = sess.get("output_tokens")
    if output_tokens is None:
        out_matches = [_to_int(m) for m in RE_OUTPUT_TOKENS.findall(text)]
        output_tokens = out_matches[-1] if out_matches else None

    api_cost_usd = sess.get("api_cost_usd")
    if api_cost_usd is None:
        cost_matches = [float(m) for m in RE_COST_USD.findall(text)]
        api_cost_usd = round(cost_matches[-1], 6) if cost_matches else None
    if api_cost_usd is None and input_tokens is not None and output_tokens is not None:
        api_cost_usd = _estimate_cost(model_slug, input_tokens, output_tokens)

    # --- Tool calls: pakai hitungan sesi (lengkap); regex log hanya jika sesi kosong ---
    tool_calls = sess.get("tool_calls")
    if tool_calls is None:
        log_calls = len(RE_TOOL_CALL_LINE.findall(text))
        tool_calls = log_calls if log_calls > 0 else tool_calls

    failed_tool_calls = len(RE_FAILED_TOOL.findall(text))
    build_attempts = len(RE_BUILD_ATTEMPT.findall(text))

    elapsed_sec = stage_meta.get("elapsed_sec")
    exec_min = round(float(elapsed_sec) / 60.0, 3) if elapsed_sec is not None else None

    return {
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "api_cost_usd": api_cost_usd,
        "cache_read_tokens": sess.get("cache_read_tokens"),
        "cache_write_tokens": sess.get("cache_write_tokens"),
        "reasoning_tokens": sess.get("reasoning_tokens"),
        "execution_time_sec": elapsed_sec,
        "execution_time_min": exec_min,
        "timed_out": stage_meta.get("timed_out"),
        "hermes_exit_code": stage_meta.get("hermes_exit_code"),
        "tool_calls": tool_calls,
        "failed_tool_calls": failed_tool_calls,
        "build_repair_iterations": build_attempts,
        "human_interventions": 0,  # Eksperimen otomatis tanpa intervensi manual
        "session_id": sess.get("session_id"),
        "cost_status": sess.get("cost_status"),
    }


def parse_trajectory_supporting_metrics(traj_dir: Path) -> dict[str, dict[str, Any]]:
    meta_path = traj_dir / "metadata.json"
    if not meta_path.exists():
        raise FileNotFoundError(f"metadata.json tidak ditemukan di {traj_dir}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    model_slug = meta["model_slug"]
    logs_dir = traj_dir / "logs"
    stages = meta.get("stages", {})

    sessions = _read_hermes_sessions(traj_dir / "hermes_home")
    stage_sessions = _resolve_stage_sessions(sessions, stages, logs_dir)

    result: dict[str, dict[str, Any]] = {}
    for stage, stage_meta in stages.items():
        result[stage] = parse_stage_logs(
            logs_dir, stage, stage_meta, model_slug, session=stage_sessions.get(stage)
        )

    # Total lintas-sesi untuk trajectory ini (dari state.db bila ada, jika tidak dari JSONL).
    if sessions:
        result["_trajectory_session_aggregate"] = _aggregate_sessions(sessions)
    else:
        fallback_records = _scan_jsonl_sessions(traj_dir / "hermes_home")
        if fallback_records:
            result["_trajectory_session_aggregate"] = _extract_from_records(fallback_records)

    if meta.get("v2_fallback"):
        fb_home = traj_dir / "v2_fallback_hermes_home"
        fb_sessions = _read_hermes_sessions(fb_home)
        fb_session = None
        if fb_sessions:
            fb_session = _resolve_stage_sessions(
                fb_sessions, {"v2_fallback": meta["v2_fallback"]}, logs_dir
            ).get("v2_fallback")
            if fb_session is None and len(fb_sessions) == 1:
                fb_session = fb_sessions[0]  # hanya ada satu sesi di home ini
        result["v2_fallback"] = parse_stage_logs(
            logs_dir, "v2_fallback", meta["v2_fallback"], model_slug, session=fb_session
        )

    out_path = traj_dir / "supporting_metrics.json"
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse Supporting Metrics dari satu folder trajectory")
    parser.add_argument("--traj-dir", required=True, help="Misal: runs/gemini-3.8-flash/S1_desk_lamp/rep_01")
    args = parser.parse_args()

    parsed = parse_trajectory_supporting_metrics(Path(args.traj_dir).resolve())
    print(json.dumps(parsed, indent=2))


if __name__ == "__main__":
    main()
