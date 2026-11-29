from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import URLError
from urllib.request import Request, urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
STARTER_REPO = ROOT_DIR / "starter-repo"
SCENARIOS_DIR = ROOT_DIR / "scenarios"
HARNESS_DIR = ROOT_DIR / "harness"
RUNS_DIR = ROOT_DIR / "runs"
HERMES_CONFIG_TEMPLATE = HARNESS_DIR / "hermes_config.yaml"

MODELS: dict[str, str] = {
    "claude-sonnet-5.5": "anthropic/claude-sonnet-5.5",
    "gpt-5.6-terra": "openai/gpt-5.6-terra",
    "deepseek-v4-pro-0813": "deepseek/deepseek-v4-pro-0813",
    "gemini-3.8-flash": "google/gemini-3.8-flash",
    "glm-5.3": "z-ai/glm-5.3",
}

SCENARIOS: dict[str, dict[str, str]] = {
    "S1_desk_lamp": {"ref_glb": "desk_lamp_ref.glb"},
    "S2_office_chair": {"ref_glb": "office_chair_ref.glb"},
    "S3_robot_arm": {"ref_glb": "robot_arm_ref.glb"},
}

SYSTEM_WRAPPER = """You are an autonomous software engineering agent working inside a local Git repository.
Rules:
1. Implement all requirements directly in the current working directory.
2. Do not ask clarifying questions; make reasonable engineering decisions consistent with the specification.
3. Preserve all existing features and debug contracts from previous stages.
4. Before finishing, verify your work with `npm run build` (and `blender --background` for 3D generation tasks when applicable) and ensure zero build errors.
5. Keep your edits focused and avoid redundant exploratory tool calls."""


class BudgetExceededError(RuntimeError):
    """Diangkat saat batas pengeluaran OpenRouter sesi ini tercapai."""


class CreditsExhaustedError(RuntimeError):
    """Diangkat saat OpenRouter mengembalikan HTTP 402 (saldo habis)."""


# ------------------------------------------------------------------
# OpenRouter Budget Monitor
# ------------------------------------------------------------------
def resolve_openrouter_api_key(project_root: Path) -> str:
    exported = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if exported:
        return exported

    api_key = ""
    try:
        with (project_root / ".env").open(encoding="utf-8-sig") as dotenv:
            for number, line in enumerate(dotenv, 1):
                assignment = re.match(r"^\s*(?:export\s+)?OPENROUTER_API_KEY\s*=(.*)$", line)
                if not assignment:
                    continue
                try:
                    values = shlex.split(assignment[1], comments=True)
                    if len(values) > 1:
                        raise ValueError
                except ValueError:
                    raise ValueError(f"Format OPENROUTER_API_KEY tidak valid di .env baris {number}.") from None
                api_key = values[0].strip() if values else ""
    except FileNotFoundError:
        pass
    return api_key


def get_openrouter_usage_usd(api_key: str) -> float | None:
    """Membaca total kumulatif usage (USD) API key dari OpenRouter."""
    req = Request(
        "https://openrouter.ai/api/v1/auth/key",
        headers={"Authorization": f"Bearer {api_key}"},
    )
    try:
        with urlopen(req, timeout=10) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
        usage = payload.get("data", {}).get("usage")
        return float(usage) if usage is not None else None
    except (URLError, TimeoutError, ValueError, KeyError) as exc:
        print(f"  [WARN] Gagal membaca usage OpenRouter: {exc}")
        return None


def check_budget_guardrail(
    api_key: str,
    start_usage: float | None,
    max_budget_usd: float,
    context_label: str,
) -> float | None:
    """Memastikan pengeluaran sesi belum melewati --max-budget-usd."""
    if max_budget_usd <= 0 or start_usage is None:
        return None
    current_usage = get_openrouter_usage_usd(api_key)
    if current_usage is None:
        return None
    spent = current_usage - start_usage
    print(f"  [BUDGET] Session spent: ${spent:.4f} / ${max_budget_usd:.2f} ({context_label})")
    if spent >= max_budget_usd:
        raise BudgetExceededError(
            f"[ABORT] Budget limit tercapai (${spent:.4f} >= ${max_budget_usd:.2f}) sebelum {context_label}."
        )
    return spent


# ------------------------------------------------------------------
# Subprocess & Git Utilities
# ------------------------------------------------------------------
def run_cmd(
    cmd: list[str],
    cwd: Path,
    env: dict[str, str] | None = None,
    timeout: int | None = None,
) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        text=True,
        capture_output=True,
        timeout=timeout,
    )


# ------------------------------------------------------------------
# Runtime teardown (auto-started Hermes gateways leak into runs/)
# ------------------------------------------------------------------
def _env_tokens(ps_line: str) -> dict[str, str]:
    """``KEY=VALUE`` entries from one ``ps eww`` line (argv tokens are not upper-case assignments)."""
    tokens: dict[str, str] = {}
    for token in ps_line.split():
        key, sep, value = token.partition("=")
        if sep and key.isupper() and key.replace("_", "").isalnum():
            tokens.setdefault(key, value)
    return tokens


def _is_within(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except (ValueError, OSError):
        return False


def _pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _protected_pids() -> set[int]:
    """This process and its ancestors: the sweep must never signal the caller or its runtime.

    A harness launched from a shell whose HERMES_HOME happens to sit under ``runs/`` (or any process
    that merely inherited one) would otherwise match its own tree.
    """
    parents: dict[int, int] = {}
    for line in (run_cmd(["ps", "-Ao", "pid=,ppid="], cwd=ROOT_DIR).stdout or "").splitlines():
        pid_text, _, ppid_text = line.strip().partition(" ")
        if pid_text.isdigit() and ppid_text.strip().isdigit():
            parents[int(pid_text)] = int(ppid_text.strip())
    protected, pid = {os.getpid()}, os.getpid()
    while True:
        pid = parents.get(pid, 0)
        if pid <= 1 or pid in protected:
            break
        protected.add(pid)
    return protected


def _terminate_pids(pids: list[int]) -> None:
    """SIGTERM, then SIGKILL whatever is still holding the trajectory after a grace period."""
    for pid in pids:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    deadline = time.monotonic() + 10.0
    while pids and time.monotonic() < deadline:
        time.sleep(0.5)
        pids = [pid for pid in pids if _pid_alive(pid)]
    for pid in pids:
        try:
            os.kill(pid, signal.SIGKILL)
        except OSError:
            pass


def _ps_table() -> str:
    """``ps`` with each process's environment (macOS/BSD ``e`` flag; own processes only)."""
    return run_cmd(["ps", "eww", "-Ao", "pid=,command="], cwd=ROOT_DIR).stdout or ""


def _cwd_pids(root: Path) -> list[int]:
    """PIDs whose working directory is inside *root* (platform binaries like ``sh`` hide their env)."""
    out = run_cmd(["lsof", "-a", "-d", "cwd", "-Fpn"], cwd=ROOT_DIR).stdout or ""
    pids: list[int] = []
    pid: int | None = None
    for line in out.splitlines():
        if line.startswith("p") and line[1:].isdigit():
            pid = int(line[1:])
        elif line.startswith("n") and pid is not None and _is_within(Path(line[1:]), root):
            pids.append(pid)
    return pids


def trajectory_processes(traj_dir: Path, hermes_home: Path) -> list[int]:
    """PIDs holding this trajectory: its HERMES_HOME in the env, its tree as cwd, or its path in argv.

    The launchd/osascript wrapper that starts the gateway carries the home only in its command line
    (its env is not readable through ``ps``), so argv and ``lsof`` cwd are matched too.
    """
    traj_text, home_text = str(traj_dir), str(hermes_home)
    protected = _protected_pids()
    pids: list[int] = []
    for line in _ps_table().splitlines():
        pid_text, sep, rest = line.strip().partition(" ")
        if not sep or not pid_text.isdigit():
            continue
        pid = int(pid_text)
        if pid in protected:
            continue
        env = _env_tokens(rest)
        if env.get("HERMES_HOME") == home_text:
            pids.append(pid)
        elif env.get("PWD") and _is_within(Path(env["PWD"]), traj_dir):
            pids.append(pid)
        elif traj_text in rest:
            pids.append(pid)
    for pid in _cwd_pids(traj_dir):
        if pid not in protected and pid not in pids:
            pids.append(pid)
    return pids


def _gateway_pid(hermes_home: Path) -> int | None:
    """Pid of the gateway that owns *hermes_home*, from the state file it publishes."""
    try:
        payload = json.loads((hermes_home / "gateway_state.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    pid = payload.get("pid")
    return pid if isinstance(pid, int) and payload.get("kind") == "hermes-gateway" else None


def stop_trajectory_runtime(traj_dir: Path, hermes_home: Path) -> None:
    """Stop the Hermes runtime ``hermes chat`` auto-started for this trajectory.

    Every stage starts a detached ``gateway run --idle-exit`` daemon whose HERMES_HOME is this
    trajectory's ``hermes_home``. The daemon counts the agent's leftover background work (a dev
    server it never stopped) as live, so its idle exit never fires and it outlives the stage — it
    keeps rewriting and re-creating ``runs/<model>/<scenario>/<rep>/hermes_home`` after the folder
    is deleted. SIGTERM the daemon: the owner-death supervisor it holds reaps the background
    process groups with it (the same thing ``hermes gateway stop`` does), and the sweep takes the
    rest of the tree.
    """
    if not traj_dir.exists():
        return
    pids = trajectory_processes(traj_dir, hermes_home)
    pid = _gateway_pid(hermes_home)
    if pid is not None and pid not in pids:
        pids.append(pid)
    _terminate_pids(pids)


def reap_stale_run_processes() -> None:
    """Stop runtimes left over from earlier runs before starting new ones.

    A daemon that survived a crash (or a harness version without the per-trajectory teardown) keeps
    rewriting its HERMES_HOME under ``runs/`` — which is what makes the folder reappear after
    deletion. Find every process whose HERMES_HOME is under ``runs/`` and stop it.
    """
    if not RUNS_DIR.exists():
        return
    stale: dict[str, list[int]] = {}
    protected = _protected_pids()
    for line in _ps_table().splitlines():
        pid_text, sep, rest = line.strip().partition(" ")
        if not sep or not pid_text.isdigit():
            continue
        pid = int(pid_text)
        if pid in protected:
            continue
        home = _env_tokens(rest).get("HERMES_HOME")
        if home and _is_within(Path(home), RUNS_DIR):
            stale.setdefault(home, []).append(pid)
    for pid in _cwd_pids(RUNS_DIR):
        if pid in protected or any(pid in pids for pids in stale.values()):
            continue
        stale.setdefault(str(RUNS_DIR), []).append(pid)
    for home, pids in stale.items():
        pid = _gateway_pid(Path(home))
        if pid is not None and pid not in pids:
            pids.append(pid)
        print(f"[CLEANUP] Stopping leaked Hermes runtime for {home} (pids: {sorted(pids)})")
        _terminate_pids(pids)


def git_init_and_commit(repo_dir: Path, message: str, tag: str | None = None):
    if not (repo_dir / ".git").exists():
        run_cmd(["git", "init"], cwd=repo_dir)
        run_cmd(["git", "config", "user.name", "Benchmark Harness"], cwd=repo_dir)
        run_cmd(["git", "config", "user.email", "harness@web3d-benchmark.local"], cwd=repo_dir)

    gitignore = repo_dir / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text("node_modules/\ndist/\n.scannerwork/\n", encoding="utf-8")

    run_cmd(["git", "add", "-A"], cwd=repo_dir)
    run_cmd(["git", "commit", "--allow-empty", "-m", message], cwd=repo_dir)
    if tag:
        run_cmd(["git", "tag", "-f", tag], cwd=repo_dir)


# ------------------------------------------------------------------
# Workspace & Prompt Preparation
# ------------------------------------------------------------------
def make_copy_ignore(root_src: Path):
    """Abaikan dist & .scannerwork hanya di root agar folder dist/ di dalam node_modules tidak terhapus."""
    root_resolved = root_src.resolve()
    root_only_ignore = {"dist", ".scannerwork"}

    def _ignore(current_dir: str, entries: list[str]) -> set[str]:
        ignored = {e for e in entries if e == ".git"}
        if Path(current_dir).resolve() == root_resolved:
            ignored |= {e for e in entries if e in root_only_ignore}
        return ignored

    return _ignore


def prepare_workspace(target_dir: Path, scenario_id: str, from_canonical_v1: bool = False):
    if target_dir.exists():
        shutil.rmtree(target_dir)

    if from_canonical_v1:
        src = SCENARIOS_DIR / scenario_id / "canonical_v1"
        shutil.copytree(src, target_dir, symlinks=True, ignore=make_copy_ignore(src))
    else:
        shutil.copytree(
            STARTER_REPO,
            target_dir,
            symlinks=True,
            ignore=make_copy_ignore(STARTER_REPO),
        )
        ref_name = SCENARIOS[scenario_id]["ref_glb"]
        ref_src = SCENARIOS_DIR / scenario_id / "ref_assets" / ref_name
        if ref_src.exists():
            assets_dst = target_dir / "public" / "assets"
            assets_dst.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ref_src, assets_dst / ref_name)

    if not (target_dir / "node_modules").exists():
        res = run_cmd(["npm", "ci"], cwd=target_dir, timeout=300)
        if res.returncode != 0:
            raise RuntimeError(f"npm ci gagal di {target_dir}:\n{res.stderr}")

    git_init_and_commit(target_dir, "Initial baseline before agent execution", tag="baseline")


def prepare_hermes_home(hermes_home: Path, max_turns: int):
    hermes_home.mkdir(parents=True, exist_ok=True)
    if HERMES_CONFIG_TEMPLATE.exists():
        cfg_text = HERMES_CONFIG_TEMPLATE.read_text(encoding="utf-8")
        # Sinkronkan max_turns di config.yaml jika ada
        if re.search(r"^\s*max_turns\s*:", cfg_text, flags=re.MULTILINE):
            cfg_text = re.sub(
                r"^(\s*max_turns\s*:\s*)\d+",
                rf"\g<1>{max_turns}",
                cfg_text,
                flags=re.MULTILINE,
            )
        (hermes_home / "config.yaml").write_text(cfg_text, encoding="utf-8")


def read_first_existing(sc_dir: Path, candidates: list[str]) -> str:
    for name in candidates:
        p = sc_dir / name
        if p.exists():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(f"Tidak ada file {candidates} di {sc_dir}")


def build_stage_prompt(scenario_id: str, stage: str) -> str:
    sc_dir = SCENARIOS_DIR / scenario_id
    if stage == "v0":
        parts = [SYSTEM_WRAPPER]
        spec_found = False
        for name in ("specification.md", "v0_prompt.md", "v0.md"):
            p = sc_dir / name
            if p.exists():
                parts.append(p.read_text(encoding="utf-8"))
                spec_found = True
                break
        arch = sc_dir / "architecture.md"
        if arch.exists():
            parts.append(arch.read_text(encoding="utf-8"))
        elif not spec_found:
            raise FileNotFoundError(f"Tidak ada specification.md / architecture.md di {sc_dir}")
        return "\n\n---\n\n".join(parts)
    if stage == "v1":
        ev1 = read_first_existing(sc_dir, ["evolution_01.md", "v1_prompt.md", "v1.md"])
        return f"{SYSTEM_WRAPPER}\n\n---\n\n{ev1}"
    if stage in ("v2", "v2_fallback"):
        ev2 = read_first_existing(sc_dir, ["evolution_02.md", "v2_prompt.md", "v2.md"])
        return f"{SYSTEM_WRAPPER}\n\n---\n\n{ev2}"
    raise ValueError(f"Unknown stage: {stage}")


# ------------------------------------------------------------------
# Stage Execution
# ------------------------------------------------------------------
def verify_build(workspace: Path, build_log_path: Path) -> bool:
    res = run_cmd(["npm", "run", "build"], cwd=workspace, timeout=180)
    build_log_path.write_text(
        f"EXIT_CODE={res.returncode}\n\n--- STDOUT ---\n{res.stdout}\n\n--- STDERR ---\n{res.stderr}\n",
        encoding="utf-8",
    )
    return res.returncode == 0


def run_hermes_stage(
    model_slug: str,
    model_id: str,
    scenario_id: str,
    stage: str,
    workspace: Path,
    hermes_home: Path,
    logs_dir: Path,
    prompt_text: str,
    api_key: str,
    max_turns: int,
    timeout_sec: int,
) -> dict[str, Any]:
    logs_dir.mkdir(parents=True, exist_ok=True)
    (logs_dir / f"{stage}_prompt.txt").write_text(prompt_text, encoding="utf-8")

    env = os.environ.copy()
    env["OPENROUTER_API_KEY"] = api_key
    env["HERMES_HOME"] = str(hermes_home)

    # Kirim prompt_text langsung ke -q (bukan "-") agar tidak terbaca sebagai string literal "-"
    cmd = [
        "hermes",
        "chat",
        "-q",
        prompt_text,
        "--provider",
        "openrouter",
        "--model",
        model_id,
        "--max-turns",
        str(max_turns),
    ]

    started_at = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    timed_out = False
    exit_code = -1
    stdout_text = ""
    stderr_text = ""

    try:
        proc = run_cmd(cmd, cwd=workspace, env=env, timeout=timeout_sec)
        exit_code = proc.returncode
        stdout_text = proc.stdout or ""
        stderr_text = proc.stderr or ""
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout_text = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr_text = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")

    elapsed_sec = round(time.monotonic() - t0, 2)
    (logs_dir / f"{stage}_stdout.log").write_text(stdout_text, encoding="utf-8")
    (logs_dir / f"{stage}_stderr.log").write_text(stderr_text, encoding="utf-8")

    # Fail-fast jika OpenRouter kehabisan kredit agar metadata.json tidak tersimpan cacat
    combined_log = stdout_text + "\n" + stderr_text
    if (
        "HTTP 402" in combined_log
        or "Billing or credits exhausted" in combined_log
        or "exceed your available credits" in combined_log
    ):
        raise CreditsExhaustedError(
            f"[ABORT] OpenRouter HTTP 402 (credits exhausted) pada {model_slug} | {scenario_id} | {stage}. "
            "Top-up kredit lalu jalankan ulang perintah yang sama untuk resume."
        )

    build_ok = verify_build(workspace, logs_dir / f"{stage}_build.log")
    git_init_and_commit(workspace, f"Snapshot after {stage}", tag=f"stage-{stage}")

    return {
        "stage": stage,
        "started_at_utc": started_at,
        "elapsed_sec": elapsed_sec,
        "timed_out": timed_out,
        "hermes_exit_code": exit_code,
        "build_ok": build_ok,
    }


def run_trajectory(
    model_slug: str,
    scenario_id: str,
    rep: int,
    args: argparse.Namespace,
    api_key: str,
    start_usage: float | None,
):
    traj_dir = RUNS_DIR / model_slug / scenario_id / f"rep_{rep:02d}"
    meta_path = traj_dir / "metadata.json"

    if meta_path.exists() and not args.overwrite:
        print(f"[SKIP] Already completed: {model_slug} | {scenario_id} | rep_{rep:02d}")
        return

    check_budget_guardrail(
        api_key, start_usage, args.max_budget_usd, f"{model_slug}/{scenario_id}/rep_{rep:02d}"
    )

    workspace = traj_dir / "workspace"
    hermes_home = traj_dir / "hermes_home"
    logs_dir = traj_dir / "logs"

    if traj_dir.exists() and args.overwrite:
        stop_trajectory_runtime(traj_dir, hermes_home)
        shutil.rmtree(traj_dir)

    print(f"\n=== START TRAJECTORY: {model_slug} | {scenario_id} | rep_{rep:02d} ===")
    try:
        prepare_workspace(workspace, scenario_id, from_canonical_v1=False)
        prepare_hermes_home(hermes_home, args.max_turns)

        model_id = MODELS[model_slug]
        stages_meta: dict[str, Any] = {}

        for stage in ("v0", "v1", "v2"):
            print(f"  -> Running {stage.upper()}...")
            prompt = build_stage_prompt(scenario_id, stage)
            res = run_hermes_stage(
                model_slug=model_slug,
                model_id=model_id,
                scenario_id=scenario_id,
                stage=stage,
                workspace=workspace,
                hermes_home=hermes_home,
                logs_dir=logs_dir,
                prompt_text=prompt,
                api_key=api_key,
                max_turns=args.max_turns,
                timeout_sec=args.timeout,
            )
            stages_meta[stage] = res
            print(
                f"     Done {stage.upper()} in {res['elapsed_sec']}s | "
                f"build_ok={res['build_ok']} | timeout={res['timed_out']}"
            )

        v2_fallback_meta = None
        if not stages_meta["v1"]["build_ok"] and (SCENARIOS_DIR / scenario_id / "canonical_v1").exists():
            check_budget_guardrail(
                api_key,
                start_usage,
                args.max_budget_usd,
                f"{model_slug}/{scenario_id}/rep_{rep:02d}/v2_fallback",
            )
            print("  -> V1 build failed. Running Isolated V2 Fallback on canonical_v1...")
            fb_workspace = traj_dir / "v2_fallback_workspace"
            fb_hermes_home = traj_dir / "v2_fallback_hermes_home"
            prepare_workspace(fb_workspace, scenario_id, from_canonical_v1=True)
            prepare_hermes_home(fb_hermes_home, args.max_turns)

            prompt_v2 = build_stage_prompt(scenario_id, "v2_fallback")
            v2_fallback_meta = run_hermes_stage(
                model_slug=model_slug,
                model_id=model_id,
                scenario_id=scenario_id,
                stage="v2_fallback",
                workspace=fb_workspace,
                hermes_home=fb_hermes_home,
                logs_dir=logs_dir,
                prompt_text=prompt_v2,
                api_key=api_key,
                max_turns=args.max_turns,
                timeout_sec=args.timeout,
            )
            print(
                f"     Done V2_FALLBACK in {v2_fallback_meta['elapsed_sec']}s | "
                f"build_ok={v2_fallback_meta['build_ok']}"
            )

        metadata = {
            "model_slug": model_slug,
            "model_id": model_id,
            "scenario_id": scenario_id,
            "repetition": rep,
            "max_turns": args.max_turns,
            "timeout_sec": args.timeout,
            "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            "stages": stages_meta,
            "v2_fallback": v2_fallback_meta,
        }
        meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
        print(f"[SAVED] {meta_path}")
    finally:
        # Both homes may have their own auto-started gateway; neither may outlive the trajectory.
        for home in (hermes_home, traj_dir / "v2_fallback_hermes_home"):
            if home.exists():
                stop_trajectory_runtime(traj_dir, home)


def main():
    parser = argparse.ArgumentParser(description="Web3D LLM Benchmark Orchestrator")
    parser.add_argument("--mode", choices=["smoke", "pilot", "main"], default="smoke")
    parser.add_argument("--only-model", choices=list(MODELS.keys()), default=None)
    parser.add_argument("--only-scenario", choices=list(SCENARIOS.keys()), default=None)
    parser.add_argument("--reps", type=int, default=None, help="Override jumlah replikasi")
    parser.add_argument("--max-turns", type=int, default=40, help="Batas maksimal turns per stage (default: 40)")
    parser.add_argument("--timeout", type=int, default=1200, help="Timeout detik per stage (default: 1200)")
    parser.add_argument(
        "--max-budget-usd",
        type=float,
        default=15.0,
        help="Batas maksimal pengeluaran sesi USD via OpenRouter (<=0 untuk nonaktif)",
    )
    parser.add_argument("--overwrite", action="store_true", help="Timpa trajectory yang sudah selesai")
    args = parser.parse_args()

    try:
        api_key = resolve_openrouter_api_key(ROOT_DIR)
    except (OSError, UnicodeError):
        print("[ERROR] Tidak dapat membaca .env di root proyek.")
        sys.exit(1)
    except ValueError as exc:
        print(f"[ERROR] {exc}")
        sys.exit(1)
    if not api_key:
        print("[ERROR] Set OPENROUTER_API_KEY di .env pada root proyek atau sebagai environment variable.")
        sys.exit(1)

    # Gateways leaked by an earlier (crashed) run keep rewriting runs/ after it is deleted; clear
    # them before starting so a stale daemon can never shadow this run.
    reap_stale_run_processes()

    if args.mode == "smoke":
        selected_models = [args.only_model] if args.only_model else ["gemini-3.8-flash"]
        selected_scenarios = [args.only_scenario] if args.only_scenario else ["S1_desk_lamp"]
        n_reps = args.reps or 1
    elif args.mode == "pilot":
        selected_models = [args.only_model] if args.only_model else list(MODELS.keys())
        selected_scenarios = [args.only_scenario] if args.only_scenario else ["S1_desk_lamp"]
        n_reps = args.reps or 2
    else:  # main
        selected_models = [args.only_model] if args.only_model else list(MODELS.keys())
        selected_scenarios = [args.only_scenario] if args.only_scenario else list(SCENARIOS.keys())
        n_reps = args.reps or 5

    start_usage = get_openrouter_usage_usd(api_key) if args.max_budget_usd > 0 else None
    if start_usage is not None:
        print(f"[INFO] OpenRouter cumulative usage awal: ${start_usage:.4f} | Budget sesi: ${args.max_budget_usd:.2f}")

    try:
        for model_slug in selected_models:
            for scenario_id in selected_scenarios:
                for rep in range(1, n_reps + 1):
                    run_trajectory(model_slug, scenario_id, rep, args, api_key, start_usage)
    except (BudgetExceededError, CreditsExhaustedError) as exc:
        print(f"\n{exc}")
        sys.exit(2)


if __name__ == "__main__":
    main()