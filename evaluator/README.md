# Evaluating Web3D snapshots

Run from the repository root. With the evaluator's Python environment, the two Node evaluator directories installed (`npm ci --prefix evaluator/rq1_functional` and `npm ci --prefix evaluator/rq2_quality_perf`), and Playwright Chromium available:

```sh
evaluator/.venv/bin/python evaluator/evaluate_all.py --runs-dir runs --results-dir results --resume
```

Use `--only-model` and `--only-scenario` to select a smoke run. The evaluator rebuilds each Git tag in a clean checkout; it does not call any generation model. Its batch output is `results/master_dataset.csv`. `--resume` reruns old snapshots without an evaluator status file and snapshots whose evaluator failed; omit `--resume` to force reevaluation. `--skip-eval` only rebuilds summaries from existing scores and cannot repair an old evaluation. Don't combine smoke results with experiment results if the run directories contain different sets of trajectories.

If a value is missing, check `evaluation_errors.json` and the corresponding `.log` in the stage's results directory:

- Missing functional or runtime measurements: check `npm_ci.log`, `build.log`, `preview.log`, and then the Playwright/profiler logs. A test suite that couldn't run is not a measured 0% pass rate.
- SonarQube metrics require a running SonarQube server, `sonar-scanner`, and a `SONAR_TOKEN` with permission to scan and read measures. Both evaluator commands read `SONAR_TOKEN` from the repository-root `.env`; an exported token or explicit `--sonar-token` overrides the file. AST complexity is available without SonarQube.
- Generated-asset runtime and RQ3 apply only to V2/V2 fallback. `rq3_3d.json` records whether the expected committed `public/assets/*_generated.glb` is missing or invalid. A missing asset is a failed generation, not a zero for Chamfer, SSIM, LPIPS, or CLIP. Valid assets need glTF Validator, Blender, and the RQ3 Python dependencies and model weights for full scoring.
- Token, cost, and tool metrics come from the trajectory's `hermes_home/state.db` when the session can be matched to a stage. Older runs without a timestamp can still be matched when their stdout includes a `Session:` ID.

```sh
evaluator/.venv/bin/python -m unittest discover -s evaluator/tests -v
WEB3D_INTEGRATION=1 evaluator/.venv/bin/python -m unittest discover -s evaluator/tests -v
```

The browser integration test uses a canonical app and a local GLB fixture; it makes no model requests.
