import argparse
import csv
import json
import sys
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent
ROOT_DIR = EVAL_DIR.parent
sys.path.insert(0, str(EVAL_DIR))

from evaluate_snapshot import evaluate_snapshot, resolve_sonar_token
from parse_supporting_metrics import parse_trajectory_supporting_metrics


def rebuild_master_dataset(results_dir: Path, out_csv: Path):
    """Membangun ulang master_dataset.csv secara bersih dari seluruh combined_summary.json."""
    summary_files = sorted(results_dir.rglob("combined_summary.json"))
    if not summary_files:
        print("[WARN] Belum ada combined_summary.json untuk digabungkan.")
        return

    rows = [json.loads(p.read_text(encoding="utf-8")) for p in summary_files]

    # Kumpulkan semua kolom secara terurut
    fieldnames: list[str] = []
    for row in rows:
        for k in row.keys():
            if k not in fieldnames:
                fieldnames.append(k)

    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"[OK] Master dataset tersimpan ({len(rows)} baris): {out_csv}")


def main():
    parser = argparse.ArgumentParser(description="Batch Evaluator untuk semua trajectories di runs/")
    parser.add_argument("--runs-dir", default=str(ROOT_DIR / "runs"))
    parser.add_argument("--results-dir", default=str(ROOT_DIR / "results"))
    parser.add_argument("--sonar-token", help="Override SONAR_TOKEN from the environment or project .env")
    parser.add_argument("--only-model", default=None, help="Filter slug model tertentu")
    parser.add_argument("--only-scenario", default=None, help="Filter scenario_id tertentu")
    parser.add_argument("--resume", action="store_true", help="Skip completed snapshots without evaluator errors")
    parser.add_argument("--skip-eval", action="store_true", help="Hanya re-parse supporting metrics & bangun ulang CSV")
    parser.add_argument("--port", type=int, default=0, help="Vite preview port (0 selects a free port)")
    args = parser.parse_args()
    sonar_token = "" if args.skip_eval else resolve_sonar_token(args.sonar_token, ROOT_DIR)

    runs_dir = Path(args.runs_dir).resolve()
    results_dir = Path(args.results_dir).resolve()

    meta_files = sorted(runs_dir.rglob("metadata.json"))
    if not meta_files:
        print(f"[ERROR] Tidak ada metadata.json ditemukan di {runs_dir}")
        sys.exit(1)

    print(f"Ditemukan {len(meta_files)} trajectories di {runs_dir}")

    had_snapshot_error = False
    for meta_path in meta_files:
        traj_dir = meta_path.parent
        meta = json.loads(meta_path.read_text(encoding="utf-8"))

        model_slug = meta["model_slug"]
        scenario_id = meta["scenario_id"]
        rep = int(meta["repetition"])

        if args.only_model and model_slug != args.only_model:
            continue
        if args.only_scenario and scenario_id != args.only_scenario:
            continue

        print(f"\n>>> Trajectory: {model_slug} | {scenario_id} | rep_{rep:02d}")
        supporting = parse_trajectory_supporting_metrics(traj_dir)

        # Susun daftar tahap yang harus dievaluasi
        stage_jobs = [
            ("v0", traj_dir / "workspace", "stage-v0", False),
            ("v1", traj_dir / "workspace", "stage-v1", False),
            ("v2", traj_dir / "workspace", "stage-v2", False),
        ]
        if meta.get("v2_fallback") and (traj_dir / "v2_fallback_workspace").exists():
            stage_jobs.append(
                ("v2_fallback", traj_dir / "v2_fallback_workspace", "stage-v2_fallback", True)
            )

        for stage, repo_dir, git_tag, is_fallback in stage_jobs:
            snap_out_dir = results_dir / model_slug / scenario_id / f"rep_{rep:02d}" / stage
            summary_json = snap_out_dir / "summary.json"
            combined_json = snap_out_dir / "combined_summary.json"

            errors_json = snap_out_dir / "evaluation_errors.json"
            if args.resume and combined_json.exists() and errors_json.exists() and not args.skip_eval:
                errors = json.loads(errors_json.read_text(encoding="utf-8"))
                if not sonar_token:
                    errors.pop("sonarqube", None)
                if not errors:
                    print(f"  [SKIP] Already evaluated: {stage}")
                    continue

            if not args.skip_eval:
                try:
                    evaluate_snapshot(
                        repo_dir=repo_dir,
                        git_tag=git_tag,
                        model_slug=model_slug,
                        scenario_id=scenario_id,
                        rep=rep,
                        stage=stage,
                        sonar_token=sonar_token,
                        port=args.port,
                        results_dir=results_dir,
                    )
                except Exception as exc:
                    print(f"  [ERROR] Evaluasi {stage} gagal: {exc}")
                    had_snapshot_error = True
                    continue

            if not summary_json.exists():
                print(f"  [WARN] summary.json belum ada untuk {stage}, lewati penggabungan.")
                continue

            # Gabungkan RQ1+RQ2+RQ3 dengan Supporting Metrics
            rq_row = json.loads(summary_json.read_text(encoding="utf-8"))
            sup_row = supporting.get(stage, {})

            combined_row = {
                "trajectory_id": f"{model_slug}__{scenario_id}__rep{rep:02d}",
                "is_fallback": is_fallback,
                **rq_row,
                "input_tokens": sup_row.get("input_tokens"),
                "output_tokens": sup_row.get("output_tokens"),
                "api_cost_usd": sup_row.get("api_cost_usd"),
                "execution_time_sec": sup_row.get("execution_time_sec"),
                "execution_time_min": sup_row.get("execution_time_min"),
                "timed_out": sup_row.get("timed_out"),
                "tool_calls": sup_row.get("tool_calls"),
                "failed_tool_calls": sup_row.get("failed_tool_calls"),
                "build_repair_iterations": sup_row.get("build_repair_iterations"),
                "human_interventions": sup_row.get("human_interventions", 0),
            }
            combined_json.write_text(json.dumps(combined_row, indent=2, allow_nan=False), encoding="utf-8")

    # Bangun ulang master_dataset.csv final yang siap masuk R/Python statistical analysis
    rebuild_master_dataset(results_dir, results_dir / "master_dataset.csv")
    if had_snapshot_error:
        sys.exit(1)


if __name__ == "__main__":
    main()