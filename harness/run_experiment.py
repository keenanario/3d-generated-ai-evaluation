from __future__ import annotations

import argparse
import json
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
STARTER_REPO = ROOT_DIR / "starter-repo"
SCENARIOS_DIR = ROOT_DIR / "scenarios"
RUNS_DIR = ROOT_DIR / "runs"
HARNESS_DIR = ROOT_DIR / "harness"
HERMES_CONFIG_TEMPLATE = HARNESS_DIR / "hermes_config.yaml"

MODELS = [
    {"slug": "claude-sonnet-5.5", "id": "anthropic/claude-sonnet-5.5"},
    {"slug": "gpt-5.6-terra", "id": "openai/gpt-5.6-terra"},
    {"slug": "deepseek-v4-pro-0813", "id": "deepseek/deepseek-v4-pro-0813"},
    {"slug": "gemini-3.8-flash", "id": "google/gemini-3.8-flash"},
    {"slug": "glm-5.3", "id": "z-ai/glm-5.3"},
]

SCENARIOS = {
    "S1_desk_lamp": {"ref_glb": "desk_lamp_ref.glb"},
    "S2_office_chair": {"ref_glb": "office_chair_ref.glb"},
    "S3_robot_arm": {"ref_glb": "robot_arm_ref.glb"},
}

SYSTEM_WRAPPER = """You are an autonomous software engineering agent working inside a local project repository.
Follow these strict rules:
1. Read all specification and architecture files provided in the prompt carefully before modifying code.
2. You may only use the available terminal and file operation tools within this workspace. Do not attempt to access external websites or download external 3D assets.
3. Ensure the project compiles cleanly (`npm run build`) with zero TypeScript or Vite bundling errors before finishing.
4. Keep the codebase clean, modular, and maintainable. Do not remove existing required contracts or debug hooks (`window.__SCENE_DEBUG__`).
5. When all requirements are implemented and verified locally, stop and provide a brief summary of changed files and verification results.
"""


def run_cmd(cmd, cwd: Path, env=None, timeout=None, input_text=None):
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        env=env,
        input=input_text,
        capture_output=True,
        text=True,
        timeout=timeout,
        check=False,
    )


def git_init_and_commit(repo_dir: Path, message: str, tag: str | None = None):
    if not (repo_dir / ".git").exists():
        run_cmd(["git", "init"], cwd=repo_dir)
        run_cmd(["git", "config", "user.email", "benchmark@local"], cwd=repo_dir)
        run_cmd(["git", "config", "user.name", "Benchmark Runner"], cwd=repo_dir)

    run_cmd(["git", "add", "-A"], cwd=repo_dir)
    run_cmd(["git", "commit", "--allow-empty", "-m", message], cwd=repo_dir)
    if tag:
        run_cmd(["git", "tag", "-f", tag], cwd=repo_dir)


def check_npm_build(repo_dir: Path) -> tuple[bool, str]:
    proc = run_cmd(["npm", "run", "build"], cwd=repo_dir, timeout=180)
    ok = proc.returncode == 0
    log = (proc.stdout + "\n" + proc.stderr).strip()[-1500:]
    return ok, log

def make_copy_ignore(root_src: Path):
    """Abaikan dist & .scannerwork hanya di root agar folder dist/ di dalam node_modules tidak ikut terhapus."""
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
        shutil.copytree(
            src,
            target_dir,
            symlinks=True,
            ignore=make_copy_ignore(src),
        )
    else:
        shutil.copytree(
            STARTER_REPO,
            target_dir,
            symlinks=True,
            ignore=make_copy_ignore(STARTER_REPO),
        )
        # Salin reference GLB khusus skenario ke public/assets/
        ref_name = SCENARIOS[scenario_id]["ref_glb"]
        ref_src = SCENARIOS_DIR / scenario_id / "ref_assets" / ref_name
        assets_dst = target_dir / "public" / "assets"
        assets_dst.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ref_src, assets_dst / ref_name)

    if not (target_dir / "node_modules").exists():
        run_cmd(["npm", "ci"], cwd=target_dir, timeout=300)

    git_init_and_commit(target_dir, "Initial baseline before agent execution", tag="baseline")


def prepare_hermes_home(hermes_home: Path, api_key: str):
    if hermes_home.exists():
        shutil.rmtree(hermes_home)
    hermes_home.mkdir(parents=True, exist_ok=True)
    shutil.copy2(HERMES_CONFIG_TEMPLATE, hermes_home / "config.yaml")
    (hermes_home / ".env").write_text(f"OPENROUTER_API_KEY={api_key}\n", encoding="utf-8")

def read_first_existing(sc_dir: Path, candidates: list[str]) -> str:
    for name in candidates:
        p = sc_dir / name
        if p.exists():
            return p.read_text(encoding="utf-8")
    raise FileNotFoundError(f"None of {candidates} found in {sc_dir}")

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
            raise FileNotFoundError(f"Tidak ada specification.md / v0_prompt.md / architecture.md di {sc_dir}")
        return "\n\n---\n\n".join(parts)
    elif stage == "v1":
        ev1 = read_first_existing(sc_dir, ["evolution_01.md", "v1_prompt.md", "v1.md"])
        return f"{SYSTEM_WRAPPER}\n\n---\n\n{ev1}"
    elif stage == "v2":
        ev2 = read_first_existing(sc_dir, ["evolution_02.md", "v2_prompt.md", "v2.md"])
        return f"{SYSTEM_WRAPPER}\n\n---\n\n{ev2}"
    raise ValueError(f"Unknown stage: {stage}")

def run_hermes_stage(
    workspace: Path,
    hermes_home: Path,
    logs_dir: Path,
    model_id: str,
    prompt_text: str,
    stage: str,
    max_turns: int,
    timeout_sec: int,
) -> dict:
    logs_dir.mkdir(parents=True, exist_ok=True)
    prompt_file = logs_dir / f"{stage}_prompt.txt"
    prompt_file.write_text(prompt_text, encoding="utf-8")

    env = os.environ.copy()
    env["HERMES_HOME"] = str(hermes_home)
    # Pastikan agent hanya melihat workspace ini
    env["PWD"] = str(workspace)

    # One-shot non-interactive Hermes CLI via OpenRouter
    # Prompt dikirim lewat stdin agar karakter shell (quotes, backticks) tidak terinterpretasi
    cmd = [
        "hermes",
        "chat",
        "-q",
        "-",
        "--provider",
        "openrouter",
        "--model",
        model_id,
        "--max-turns",
        str(max_turns),
    ]

    t0 = time.monotonic()
    started_at = datetime.now(timezone.utc).isoformat()
    timed_out = False
    exit_code = -1
    stdout_str = ""
    stderr_str = ""

    try:
        proc = run_cmd(cmd, cwd=workspace, env=env, timeout=timeout_sec, input_text=prompt_text)
        exit_code = proc.returncode
        stdout_str = proc.stdout
        stderr_str = proc.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        stdout_str = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        stderr_str = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")

    elapsed_sec = round(time.monotonic() - t0, 2)

    (logs_dir / f"{stage}_stdout.log").write_text(stdout_str, encoding="utf-8")
    (logs_dir / f"{stage}_stderr.log").write_text(stderr_str, encoding="utf-8")

    # Verifikasi build pasca-tahap
    build_ok, build_tail = check_npm_build(workspace)
    (logs_dir / f"{stage}_build.log").write_text(build_tail, encoding="utf-8")

    git_init_and_commit(workspace, f"Snapshot after {stage}", tag=f"stage-{stage}")

    return {
        "stage": stage,
        "started_at_utc": started_at,
        "elapsed_sec": elapsed_sec,
        "timed_out": timed_out,
        "hermes_exit_code": exit_code,
        "build_success": build_ok,
    }



def run_trajectory(model: dict, scenario_id: str, rep: int, args, api_key: str):
    traj_dir = RUNS_DIR / model["slug"] / scenario_id / f"rep_{rep:02d}"
    workspace = traj_dir / "workspace"
    hermes_home = traj_dir / "hermes_home"
    logs_dir = traj_dir / "logs"
    meta_path = traj_dir / "metadata.json"

    if meta_path.exists() and not args.overwrite:
        print(f"[SKIP] Already completed: {traj_dir}")
        return

    print(f"\n=== START TRAJECTORY: {model['slug']} | {scenario_id} | rep_{rep:02d} ===")
    prepare_workspace(workspace, scenario_id, from_canonical_v1=False)
    prepare_hermes_home(hermes_home, api_key)

    meta = {
        "model_slug": model["slug"],
        "model_id": model["id"],
        "scenario_id": scenario_id,
        "repetition": rep,
        "mode": args.mode,
        "max_turns": args.max_turns,
        "timeout_sec": args.timeout_sec,
        "stages": {},
        "v2_fallback": None,
    }

    # Jalur Utama Kumulatif: V0 -> V1 -> V2
    for stage in ("v0", "v1", "v2"):
        print(f"  -> Running {stage.upper()}...")
        prompt = build_stage_prompt(scenario_id, stage)
        res = run_hermes_stage(
            workspace=workspace,
            hermes_home=hermes_home,
            logs_dir=logs_dir,
            model_id=model["id"],
            prompt_text=prompt,
            stage=stage,
            max_turns=args.max_turns,
            timeout_sec=args.timeout_sec,
        )
        meta["stages"][stage] = res
        print(f"     Done {stage.upper()} in {res['elapsed_sec']}s | build_ok={res['build_success']} | timeout={res['timed_out']}")

    # Jalur Fallback V2: jika V1 gagal build, uji V2 secara terisolasi di atas canonical_v1
    if not meta["stages"]["v1"]["build_success"]:
        print("  -> V1 build failed. Running Isolated V2 Fallback on canonical_v1...")
        fb_workspace = traj_dir / "v2_fallback_workspace"
        fb_hermes_home = traj_dir / "v2_fallback_hermes_home"
        prepare_workspace(fb_workspace, scenario_id, from_canonical_v1=True)
        prepare_hermes_home(fb_hermes_home, api_key)

        prompt_v2 = build_stage_prompt(scenario_id, "v2")
        fb_res = run_hermes_stage(
            workspace=fb_workspace,
            hermes_home=fb_hermes_home,
            logs_dir=logs_dir,
            model_id=model["id"],
            prompt_text=prompt_v2,
            stage="v2_fallback",
            max_turns=args.max_turns,
            timeout_sec=args.timeout_sec,
        )
        fb_res["is_fallback"] = True
        meta["v2_fallback"] = fb_res

    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"[SAVED] {meta_path}")


def main():
    parser = argparse.ArgumentParser(description="Web-3D LLM Benchmark Orchestrator")
    parser.add_argument("--mode", choices=["pilot", "main", "smoke"], default="pilot")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--max-turns", type=int, default=80)
    parser.add_argument("--timeout-sec", type=int, default=2700)  # 45 menit
    parser.add_argument("--overwrite", action="store_true")
    parser.add_argument("--only-model", default=None, help="Filter satu slug model tertentu")
    args = parser.parse_args()

    api_key = os.environ.get("OPENROUTER_API_KEY", "").strip()
    if not api_key:
        print("[ERROR] OPENROUTER_API_KEY belum diset di environment.", file=sys.stderr)
        sys.exit(1)

    selected_models = [m for m in MODELS if not args.only_model or m["slug"] == args.only_model]
    if args.mode == "smoke":
        scenario_list = ["S1_desk_lamp"]
        reps = [1]
    elif args.mode == "pilot":
        scenario_list = ["S1_desk_lamp"]
        reps = [1, 2]
    else:
        scenario_list = list(SCENARIOS.keys())
        reps = [1, 2, 3, 4, 5]

    schedule = [
        (model, sc, rep)
        for rep in reps
        for sc in scenario_list
        for model in selected_models
    ]

    rng = random.Random(args.seed)
    rng.shuffle(schedule)
    print(f"Total trajectories scheduled ({args.mode}): {len(schedule)}")

    for model, sc, rep in schedule:
        run_trajectory(model, sc, rep, args, api_key)


if __name__ == "__main__":
    main()