import json
import os
import sqlite3
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from evaluator.parse_supporting_metrics import parse_trajectory_supporting_metrics
from harness.run_experiment import run_hermes_stage


class SupportingMetricsTest(unittest.TestCase):
    def test_saved_session_ids_recover_legacy_runs_without_timestamps(self):
        with tempfile.TemporaryDirectory() as tmp:
            traj = Path(tmp)
            (traj / "hermes_home").mkdir()
            (traj / "logs").mkdir()
            (traj / "metadata.json").write_text(json.dumps({
                "model_slug": "fixture",
                "stages": {"v0": {}, "v1": {"started_at_utc": "2026-01-01T00:00:00+00:00"}, "v2": {}},
            }))
            with sqlite3.connect(traj / "hermes_home/state.db") as db:
                db.execute("CREATE TABLE sessions (id TEXT, started_at REAL, input_tokens INT, "
                           "output_tokens INT, tool_call_count INT, estimated_cost_usd REAL)")
                db.executemany("INSERT INTO sessions VALUES (?, ?, ?, ?, ?, ?)", [
                    ("session-zero", 1767225600.0, 12, 6, 0, 0.1),
                    ("session-one", 1767225602.0, 22, 9, 3, 0.2),
                ])
            (traj / "logs/v0_stdout.log").write_text("\x1b[36mSession: session-zero\x1b[0m\n")
            metrics = parse_trajectory_supporting_metrics(traj)
            self.assertEqual(metrics["v0"]["input_tokens"], 12)
            self.assertEqual(metrics["v0"]["tool_calls"], 0)
            self.assertEqual(metrics["v1"]["api_cost_usd"], 0.2)
            self.assertIsNone(metrics["v2"]["input_tokens"])

    def test_harness_records_utc_start_of_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            workspace = root / "workspace"
            workspace.mkdir()
            (workspace / "package.json").write_text('{"scripts":{"build":"true"}}')
            hermes = root / "hermes"
            hermes.write_text("#!/bin/sh\nprintf 'Session: test-stage-1\\n'\n")
            hermes.chmod(0o755)
            before = datetime.now(timezone.utc)
            with patch.dict(os.environ, {"PATH": f"{root}{os.pathsep}{os.environ['PATH']}"}):
                stage = run_hermes_stage("fixture", "fixture", "S1_desk_lamp", "v0", workspace,
                                         root / "hermes_home", root / "logs", "fixture", "test", 1, 10)
            self.assertTrue(stage["build_ok"])
            start = datetime.fromisoformat(stage.get("started_at_utc", "1970-01-01T00:00:00+00:00"))
            self.assertTrue(before <= start <= datetime.now(timezone.utc))
