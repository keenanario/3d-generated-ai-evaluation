import csv
import json
import math
import os
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluator import evaluate_snapshot as snapshot


class PlaywrightReportTest(unittest.TestCase):
    def test_missing_or_empty_report_is_not_a_measured_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "rq1.json"
            for payload in (None, {"suites": []}):
                with self.subTest(payload=payload):
                    if payload is not None:
                        report.write_text(json.dumps(payload))
                    self.assertIsNone(snapshot.parse_playwright_report(report)["fpr_pct"])


class MasterMetricsTest(unittest.TestCase):
    def test_reevaluation_replaces_the_previous_snapshot_row(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = Path(tmp) / "master_metrics.csv"
            key = {"model": "fixture", "scenario": "S1_desk_lamp", "rep": 1, "stage": "v0"}
            snapshot.upsert_master_csv({**key, "fpr_pct": None}, report)
            snapshot.upsert_master_csv({**key, "fpr_pct": 100.0}, report)
            with report.open(newline="") as f:
                self.assertEqual([r["fpr_pct"] for r in csv.DictReader(f)], ["100.0"])


def make_fixture(repo):
    scenario = "S1_desk_lamp"
    canonical = f"scenarios/{scenario}/canonical_v1"
    repo.mkdir(parents=True)
    archive = subprocess.check_output(["git", "archive", f"HEAD:{canonical}"], cwd=snapshot.ROOT_DIR)
    subprocess.run(["tar", "-xf", "-", "-C", str(repo)], input=archive, check=True)

    def git(*args):
        subprocess.run(["git", *args], cwd=repo, check=True)

    git("init", "-q")
    git("add", "-A")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "fixture v1")
    for stage in ("v0", "v1"):
        git("tag", f"stage-{stage}")
    ref = repo / "public/assets/desk_lamp_ref.glb"
    ref.with_name("desk_lamp_generated.glb").write_bytes(ref.read_bytes())
    config = repo / "src/config/scenario.ts"
    config.write_text(config.read_text().replace("desk_lamp_ref.glb", "desk_lamp_generated.glb"))
    git("add", "-A")
    git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.com", "commit", "-qm", "fixture v2")
    git("tag", "stage-v2")
    # Untagged changes must not be built or measured.
    (repo / "src/main.tsx").write_text("invalid TypeScript @@@\n")


@unittest.skipUnless(os.environ.get("WEB3D_INTEGRATION"), "requires npm, Playwright Chromium and a WebGL-capable host")
class SnapshotIntegrationTest(unittest.TestCase):
    def test_tagged_snapshot_produces_rq1_and_runtime_metrics(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            repo = tmp / "workspace"
            results = tmp / "results"
            make_fixture(repo)
            with patch.object(snapshot, "RESULTS_DIR", results):
                snapshot.evaluate_snapshot(repo, "stage-v1", "fixture", "S1_desk_lamp", 1, "v1", "")
            run = results / "fixture/S1_desk_lamp/rep_01/v1"
            summary = json.loads((run / "summary.json").read_text())
            self.assertTrue(summary["build_success"])
            self.assertEqual(summary["tests_total"], 11)
            self.assertTrue(math.isfinite(summary["fpr_pct"]))
            self.assertTrue(math.isfinite(summary["std_median_fps"]))
            self.assertTrue(math.isfinite(summary["cyclomatic_p90"]))
            self.assertIsNone(summary["gen_median_fps"])
            self.assertIsNone(summary["agsr_success"])
            self.assertEqual((repo / "src/main.tsx").read_text(), "invalid TypeScript @@@\n")
