from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shlex
import signal
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

ROOT_DIR = Path(__file__).resolve().parent.parent
EVAL_DIR = ROOT_DIR / "evaluator"
SCENARIOS_DIR = ROOT_DIR / "scenarios"
RESULTS_DIR = ROOT_DIR / "results"
VENV_PYTHON = EVAL_DIR / ".venv" / "bin" / "python"

SCENARIO_GLBS = {
    "S1_desk_lamp": ("desk_lamp_ref.glb", "desk_lamp_generated.glb"),
    "S2_office_chair": ("office_chair_ref.glb", "office_chair_generated.glb"),
    "S3_robot_arm": ("robot_arm_ref.glb", "robot_arm_generated.glb"),
}

def resolve_sonar_token(explicit: str | None, project_root: Path) -> str:
    if explicit is not None:
        return explicit
    exported = os.environ.get("SONAR_TOKEN")
    if exported is not None:
        return exported

    token = ""
    try:
        with (project_root / ".env").open(encoding="utf-8-sig") as dotenv:
            for number, line in enumerate(dotenv, 1):
                assignment = re.match(r"^\s*(?:export\s+)?SONAR_TOKEN\s*=(.*)$", line)
                if not assignment:
                    continue
                try:
                    values = shlex.split(assignment[1], comments=True)
                    if len(values) > 1:
                        raise ValueError
                except ValueError:
                    raise ValueError(f"Invalid SONAR_TOKEN assignment in .env at line {number}") from None
                token = values[0] if values else ""
    except FileNotFoundError:
        pass
    return token


def get_free_port(port: int = 0) -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("127.0.0.1", port))
        return s.getsockname()[1]

def wait_for_server(url: str, proc: subprocess.Popen, timeout_sec: int = 20) -> bool:
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        if proc.poll() is not None:
            return False
        try:
            with urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False

def parse_playwright_report(report_path: Path) -> dict:
    data = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else {}
    total = passed = failed = v0_failed = 0

    def walk_suites(suites):
        nonlocal total, passed, failed, v0_failed
        for s in suites:
            for spec in s.get("specs", []):
                title = spec.get("title", "")
                for t in spec.get("tests", []):
                    if not t.get("results") or t.get("status") == "skipped":
                        continue
                    total += 1
                    ok = t.get("status") == "expected"
                    if ok:
                        passed += 1
                    else:
                        failed += 1
                        if title.startswith("V0-"):
                            v0_failed += 1
            walk_suites(s.get("suites", []))

    walk_suites(data.get("suites", []))
    fpr = round((passed / total) * 100.0, 2) if total else None
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "v0_regression_failures": v0_failed if total else None,
        "fpr_pct": fpr,
    }


def upsert_master_csv(row: dict, csv_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    key_fields = ("model", "scenario", "rep", "stage")

    def snapshot_key(record):
        return tuple(str(record[name]) for name in key_fields)

    rows = {}
    if csv_path.exists():
        with csv_path.open(newline="", encoding="utf-8") as f:
            rows = {snapshot_key(record): record for record in csv.DictReader(f)}
    rows[snapshot_key(row)] = row

    with tempfile.NamedTemporaryFile(mode="w", dir=csv_path.parent, newline="", encoding="utf-8", delete=False) as f:
        writer = csv.DictWriter(f, fieldnames=list(row), extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows.values())
    Path(f.name).replace(csv_path)


def run_logged(cmd, log_path: Path, *, cwd: Path, timeout: int, env=None):
    with log_path.open("w", encoding="utf-8") as log:
        return subprocess.run(cmd, cwd=cwd, timeout=timeout, env=env, stdout=log, stderr=subprocess.STDOUT)


def collect_report(name, path, cmd, errors, *, cwd, timeout, env=None, parse=None, returncodes=(0,)):
    log_path = path.with_suffix(".log")
    path.unlink(missing_ok=True)
    try:
        proc = run_logged(cmd, log_path, cwd=cwd, env=env, timeout=timeout)
        if proc.returncode not in returncodes:
            raise RuntimeError(f"exit code {proc.returncode}")
        if parse is not None:
            return parse(path)
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError, RuntimeError, subprocess.TimeoutExpired) as exc:
        errors[name] = f"{exc}; see {log_path.name}"
        return {}


def read_functional_metrics(path: Path) -> dict:
    report = json.loads(path.read_text(encoding="utf-8"))
    metrics = parse_playwright_report(path)
    if report.get("errors") or report.get("stats", {}).get("skipped") or not metrics["total"]:
        raise RuntimeError("Playwright did not complete the selected suite")
    return metrics


def evaluate_snapshot(
    repo_dir: Path,
    git_tag: str,
    model_slug: str,
    scenario_id: str,
    rep: int,
    stage: str,
    sonar_token: str,
    port: int = 0,
    results_dir: Path | None = None,
):
    results_dir = results_dir.resolve() if results_dir is not None else RESULTS_DIR
    out_dir = results_dir / model_slug / scenario_id / f"rep_{rep:02d}" / stage
    out_dir.mkdir(parents=True, exist_ok=True)

    ref_glb_name, gen_glb_name = SCENARIO_GLBS[scenario_id]
    ref_glb_path = SCENARIOS_DIR / scenario_id / "ref_assets" / ref_glb_name
    ref_views_dir = SCENARIOS_DIR / scenario_id / "ref_assets" / "views"
    is_v2 = stage in ("v2", "v2_fallback")
    errors = {}

    # Evaluate only the committed snapshot, not the final workspace's ignored or dirty files.
    with tempfile.TemporaryDirectory(prefix="eval_snap_") as tmp:
        work_dir = Path(tmp) / "app"
        subprocess.run(["git", "clone", "--quiet", "--no-checkout", str(repo_dir.resolve()), str(work_dir)], check=True)
        subprocess.run(["git", "checkout", "--quiet", "--detach", f"refs/tags/{git_tag}"], cwd=work_dir, check=True)
        gen_glb_path = work_dir / "public/assets" / gen_glb_name

        # 1. Build Check
        build_ok = None
        try:
            install = run_logged(["npm", "ci"], out_dir / "npm_ci.log", cwd=work_dir, timeout=300)
            if install.returncode != 0:
                errors["build"] = f"npm ci exited {install.returncode}; see npm_ci.log"
            else:
                build = run_logged(["npm", "run", "build"], out_dir / "build.log", cwd=work_dir, timeout=180)
                build_ok = build.returncode == 0
        except (OSError, subprocess.TimeoutExpired) as exc:
            errors["build"] = str(exc)

        # 2. RQ2 Static Analysis (dijalankan meski build gagal jika folder src/ ada)
        static_json = out_dir / "rq2_static.json"
        static_res = {}
        if (work_dir / "src").is_dir():
            proj_key = f"{model_slug}_{scenario_id}_r{rep}_{stage}".replace(".", "_")
            static_res = collect_report(
                "rq2_static", static_json,
                [
                    "node",
                    str(EVAL_DIR / "rq2_quality_perf" / "analyze_static.mjs"),
                    "--project-dir",
                    str(work_dir),
                    "--project-key",
                    proj_key,
                    "--output",
                    str(static_json),
                ],
                errors, cwd=work_dir, timeout=180, env={**os.environ, "SONAR_TOKEN": sonar_token},
            )
            if static_res.get("sonar_error"):
                errors["sonarqube"] = f"{static_res['sonar_error']}; see {static_json.with_suffix('.log').name}"

        # 3. RQ1 Functional & RQ2 Runtime Performance (butuh build sukses)
        rq1_res = {}
        perf_std = {}
        perf_gen = {}

        if build_ok:
            server = None
            try:
                dynamic_port = get_free_port(port)
                preview_url = f"http://127.0.0.1:{dynamic_port}"
                with (out_dir / "preview.log").open("w", encoding="utf-8") as log:
                    server = subprocess.Popen(
                        [str(work_dir / "node_modules/.bin/vite"), "preview", "--host", "127.0.0.1",
                         "--port", str(dynamic_port), "--strictPort"],
                        cwd=work_dir, stdout=log, stderr=subprocess.STDOUT, start_new_session=True,
                    )
                if not wait_for_server(preview_url, server):
                    raise RuntimeError(f"Vite preview server failed to start on port {dynamic_port}.")

                # --- RQ1: Playwright Hidden Functional Tests ---
                pw_report = out_dir / "rq1_playwright.json"
                pw_dir = EVAL_DIR / "rq1_functional"
                test_target = ["tests/v0.spec.ts"] if stage == "v0" else []
                rq1_res = collect_report(
                    "rq1", pw_report,
                    [str(pw_dir / "node_modules/.bin/playwright"), "test", *test_target,
                     "--output", str(out_dir / "playwright_artifacts")],
                    errors, cwd=pw_dir, timeout=420,
                    env={**os.environ, "APP_URL": preview_url, "SCENARIO_ID": scenario_id,
                         "REPORT_PATH": str(pw_report)},
                    parse=read_functional_metrics, returncodes=(0, 1),
                )

                profiler = ["node", str(EVAL_DIR / "rq2_quality_perf/profile_perf.mjs"), "--url", preview_url]
                perf_std_json = out_dir / "rq2_perf_standard.json"
                perf_std = collect_report(
                    "rq2_standard", perf_std_json,
                    [*profiler, "--override-glb", str(ref_glb_path), "--output", str(perf_std_json)],
                    errors, cwd=EVAL_DIR, timeout=120,
                )
                if is_v2 and gen_glb_path.is_file() and gen_glb_path.stat().st_size:
                    perf_gen_json = out_dir / "rq2_perf_generated.json"
                    perf_gen = collect_report(
                        "rq2_generated", perf_gen_json,
                        [*profiler, "--require-glb", gen_glb_name, "--output", str(perf_gen_json)],
                        errors, cwd=EVAL_DIR, timeout=120,
                    )
            except (OSError, RuntimeError) as exc:
                errors["preview"] = f"{exc}; see preview.log"
            finally:
                if server is not None:
                    try:
                        os.killpg(server.pid, signal.SIGTERM)
                    except ProcessLookupError:
                        pass
                    try:
                        server.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(server.pid, signal.SIGKILL)
                        server.wait()

        # 4. RQ3 3D Asset Evaluation (khusus V2 / v2_fallback)
        rq3_res = {}
        if is_v2:
            rq3_json = out_dir / "rq3_3d.json"
            views_dir = out_dir / "rendered_views"
            rq3_res = collect_report(
                "rq3", rq3_json,
                [
                    str(VENV_PYTHON) if VENV_PYTHON.is_file() else sys.executable,
                    str(EVAL_DIR / "rq3_3d_assets" / "eval_3d.py"),
                    "--scenario",
                    scenario_id,
                    "--gen-glb",
                    str(gen_glb_path),
                    "--ref-glb",
                    str(ref_glb_path),
                    "--ref-views",
                    str(ref_views_dir),
                    "--save-views-dir",
                    str(views_dir),
                    "--output",
                    str(rq3_json),
                ],
                errors, cwd=work_dir, timeout=300,
            )
            errors.update({f"rq3_{key}": value for key, value in rq3_res.get("errors", {}).items()})

    # 5. Gabungkan ke satu baris ringkasan untuk analisis statistik
    flat_row = {
        "model": model_slug,
        "scenario": scenario_id,
        "rep": rep,
        "stage": stage,
        "build_success": build_ok,
        # RQ1
        "fpr_pct": rq1_res.get("fpr_pct"),
        "tests_passed": rq1_res.get("passed"),
        "tests_total": rq1_res.get("total"),
        "v0_regression_failures": rq1_res.get("v0_regression_failures"),
        # RQ2 Static
        "ncloc": static_res.get("ncloc"),
        "code_smells": static_res.get("code_smells"),
        "code_smell_density": static_res.get("code_smell_density"),
        "cyclomatic_p90": static_res.get("cyclomatic_p90"),
        "code_duplication_pct": static_res.get("code_duplication_pct"),
        # RQ2 Runtime (Standard Asset Mode)
        "std_p95_frame_ms": perf_std.get("p95_frame_time_ms"),
        "std_median_fps": perf_std.get("median_fps"),
        "std_loading_ms": perf_std.get("loading_time_ms"),
        "std_peak_mem_mb": perf_std.get("peak_memory_mb"),
        # RQ2 Runtime (Generated Asset Mode - V2 only)
        "gen_p95_frame_ms": perf_gen.get("p95_frame_time_ms"),
        "gen_median_fps": perf_gen.get("median_fps"),
        # RQ3 (V2 only)
        "agsr_success": rq3_res.get("asset_generation_success"),
        "gltf_errors": (rq3_res.get("gltf_validation") or {}).get("num_errors"),
        "geom_compliance_pct": (rq3_res.get("geometry") or {}).get("geometry_compliance_pct"),
        "chamfer_aligned": (rq3_res.get("chamfer") or {}).get("chamfer_distance_aligned"),
        "multiview_ssim": (rq3_res.get("visual") or {}).get("multiview_ssim_mean"),
        "multiview_lpips": (rq3_res.get("visual") or {}).get("multiview_lpips_mean"),
        "multiview_clip": (rq3_res.get("visual") or {}).get("multiview_clip_sim_mean"),
    }

    (out_dir / "summary.json").write_text(json.dumps(flat_row, indent=2, allow_nan=False), encoding="utf-8")
    (out_dir / "evaluation_errors.json").write_text(json.dumps(errors, indent=2), encoding="utf-8")
    for evaluator, message in errors.items():
        print(f"[WARN] {stage}/{evaluator}: {message}")
    upsert_master_csv(flat_row, results_dir / "master_metrics.csv")
    print(f"[DONE] Snapshot evaluated: {model_slug} / {scenario_id} / rep_{rep:02d} / {stage}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate one experimental snapshot (RQ1+RQ2+RQ3)")
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--git-tag", required=True, help="Misal: stage-v0, stage-v1, stage-v2")
    parser.add_argument("--model", required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--rep", type=int, required=True)
    parser.add_argument("--stage", required=True, choices=["v0", "v1", "v2", "v2_fallback"])
    parser.add_argument("--sonar-token", help="Override SONAR_TOKEN from the environment or project .env")
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument("--port", type=int, default=0, help="Vite preview port (0 selects a free port)")
    args = parser.parse_args()

    evaluate_snapshot(
        repo_dir=Path(args.repo_dir).resolve(),
        git_tag=args.git_tag,
        model_slug=args.model,
        scenario_id=args.scenario,
        rep=args.rep,
        stage=args.stage,
        sonar_token=resolve_sonar_token(args.sonar_token, ROOT_DIR),
        results_dir=args.results_dir,
        port=args.port,
    )


if __name__ == "__main__":
    main()