import argparse
import csv
import json
import os
import shutil
import subprocess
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


def wait_for_server(url: str, timeout_sec: int = 20):
    deadline = time.monotonic() + timeout_sec
    while time.monotonic() < deadline:
        try:
            with urlopen(url, timeout=2) as resp:
                if resp.status == 200:
                    return True
        except Exception:
            time.sleep(0.4)
    return False


def parse_playwright_report(report_path: Path) -> dict:
    if not report_path.exists():
        return {"total": 0, "passed": 0, "failed": 0, "v0_failed": 0, "fpr_pct": 0.0}

    data = json.loads(report_path.read_text(encoding="utf-8"))
    total = passed = failed = v0_failed = 0

    def walk_suites(suites):
        nonlocal total, passed, failed, v0_failed
        for s in suites:
            for spec in s.get("specs", []):
                title = spec.get("title", "")
                for t in spec.get("tests", []):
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
    fpr = round((passed / total) * 100.0, 2) if total > 0 else 0.0
    return {
        "total": total,
        "passed": passed,
        "failed": failed,
        "v0_regression_failures": v0_failed,
        "fpr_pct": fpr,
    }


def append_to_master_csv(row: dict, csv_path: Path):
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    file_exists = csv_path.exists()
    fieldnames = list(row.keys())
    with csv_path.open("a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def evaluate_snapshot(
    repo_dir: Path,
    git_tag: str,
    model_slug: str,
    scenario_id: str,
    rep: int,
    stage: str,
    sonar_token: str,
    port: int = 4173,
):
    out_dir = RESULTS_DIR / model_slug / scenario_id / f"rep_{rep:02d}" / stage
    out_dir.mkdir(parents=True, exist_ok=True)

    ref_glb_name, gen_glb_name = SCENARIO_GLBS[scenario_id]
    ref_glb_path = SCENARIOS_DIR / scenario_id / "ref_assets" / ref_glb_name
    ref_views_dir = SCENARIOS_DIR / scenario_id / "ref_assets" / "views"

    # Salin repo ke folder kerja sementara & checkout tag snapshot yang diminta
    with tempfile.TemporaryDirectory(prefix="eval_snap_") as tmp:
        work_dir = Path(tmp) / "app"
        shutil.copytree(repo_dir, work_dir, symlinks=True)
        subprocess.run(["git", "checkout", git_tag], cwd=str(work_dir), check=True, stdout=subprocess.DEVNULL)

        # 1. Build Check
        build_proc = subprocess.run(["npm", "run", "build"], cwd=str(work_dir), capture_output=True, text=True)
        build_ok = build_proc.returncode == 0

        # 2. RQ2 Static Analysis (dijalankan meski build gagal jika folder src/ ada)
        static_json = out_dir / "rq2_static.json"
        static_res = {}
        if sonar_token and (work_dir / "src").exists():
            proj_key = f"{model_slug}_{scenario_id}_r{rep}_{stage}".replace(".", "_")
            s_proc = subprocess.run(
                [
                    "node",
                    str(EVAL_DIR / "rq2_quality_perf" / "analyze_static.mjs"),
                    "--project-dir",
                    str(work_dir),
                    "--project-key",
                    proj_key,
                    "--sonar-token",
                    sonar_token,
                    "--output",
                    str(static_json),
                ],
                capture_output=True,
                text=True,
            )
            if s_proc.returncode == 0 and static_json.exists():
                static_res = json.loads(static_json.read_text(encoding="utf-8"))

        # 3. RQ1 Functional & RQ2 Runtime Performance (butuh build sukses)
        rq1_res = {"total": 0, "passed": 0, "failed": 0, "v0_regression_failures": None, "fpr_pct": 0.0}
        perf_std = {}
        perf_gen = {}

        if build_ok:
            preview_url = f"http://localhost:{port}"
            server = subprocess.Popen(
                ["npm", "run", "preview", "--", "--port", str(port), "--strictPort"],
                cwd=str(work_dir),
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            try:
                if not wait_for_server(preview_url):
                    raise RuntimeError("Vite preview server failed to start.")

                # RQ1 Playwright Tests
                rq1_json = out_dir / "rq1_playwright.json"
                pw_env = os.environ.copy()
                pw_env["SCENARIO_ID"] = scenario_id
                pw_env["APP_URL"] = preview_url
                pw_env["REPORT_PATH"] = str(rq1_json)

                test_target = ["tests/v0.spec.ts"] if stage == "v0" else []
                subprocess.run(
                    ["npx", "playwright", "test", *test_target],
                    cwd=str(EVAL_DIR / "rq1_functional"),
                    env=pw_env,
                    check=False,
                )
                rq1_res = parse_playwright_report(rq1_json)

                # RQ2 Performance: Standard Asset Mode (override GLB dengan ref.glb)
                perf_std_json = out_dir / "rq2_perf_standard.json"
                p1 = subprocess.run(
                    [
                        "node",
                        str(EVAL_DIR / "rq2_quality_perf" / "profile_perf.mjs"),
                        "--url",
                        preview_url,
                        "--override-glb",
                        str(ref_glb_path),
                        "--output",
                        str(perf_std_json),
                    ],
                    capture_output=True,
                    text=True,
                )
                if p1.returncode == 0 and perf_std_json.exists():
                    perf_std = json.loads(perf_std_json.read_text(encoding="utf-8"))

                # RQ2 Performance: Generated Asset Mode (khusus V2 / v2_fallback)
                if stage in ("v2", "v2_fallback"):
                    perf_gen_json = out_dir / "rq2_perf_generated.json"
                    p2 = subprocess.run(
                        [
                            "node",
                            str(EVAL_DIR / "rq2_quality_perf" / "profile_perf.mjs"),
                            "--url",
                            preview_url,
                            "--output",
                            str(perf_gen_json),
                        ],
                        capture_output=True,
                        text=True,
                    )
                    if p2.returncode == 0 and perf_gen_json.exists():
                        perf_gen = json.loads(perf_gen_json.read_text(encoding="utf-8"))
            finally:
                server.terminate()
                server.wait(timeout=5)

        # 4. RQ3 3D Asset Evaluation (khusus V2 / v2_fallback)
        rq3_res = {}
        if stage in ("v2", "v2_fallback"):
            gen_glb_path = work_dir / "public" / "assets" / gen_glb_name
            rq3_json = out_dir / "rq3_3d.json"
            views_dir = out_dir / "rendered_views"
            subprocess.run(
                [
                    str(VENV_PYTHON),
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
                check=False,
            )
            if rq3_json.exists():
                rq3_res = json.loads(rq3_json.read_text(encoding="utf-8"))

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

    (out_dir / "summary.json").write_text(json.dumps(flat_row, indent=2), encoding="utf-8")
    append_to_master_csv(flat_row, RESULTS_DIR / "master_metrics.csv")
    print(f"[DONE] Snapshot evaluated: {model_slug} / {scenario_id} / rep_{rep:02d} / {stage}")


def main():
    parser = argparse.ArgumentParser(description="Evaluate one experimental snapshot (RQ1+RQ2+RQ3)")
    parser.add_argument("--repo-dir", required=True)
    parser.add_argument("--git-tag", required=True, help="Misal: stage-v0, stage-v1, stage-v2")
    parser.add_argument("--model", required=True)
    parser.add_argument("--scenario", required=True)
    parser.add_argument("--rep", type=int, required=True)
    parser.add_argument("--stage", required=True, choices=["v0", "v1", "v2", "v2_fallback"])
    parser.add_argument("--sonar-token", default=os.environ.get("SONAR_TOKEN", ""))
    args = parser.parse_args()

    evaluate_snapshot(
        repo_dir=Path(args.repo_dir).resolve(),
        git_tag=args.git_tag,
        model_slug=args.model,
        scenario_id=args.scenario,
        rep=args.rep,
        stage=args.stage,
        sonar_token=args.sonar_token,
    )


if __name__ == "__main__":
    main()