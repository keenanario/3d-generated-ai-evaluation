import io
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evaluator import evaluate_snapshot as snapshot
from evaluator import evaluate_all as batch


class SonarTokenTest(unittest.TestCase):
    def invoke_snapshot(self, root, env, extra_args=()):
        argv = ["evaluate_snapshot.py", "--repo-dir", str(root), "--git-tag", "stage-v0",
                "--model", "fixture", "--scenario", "S1_desk_lamp", "--rep", "1", "--stage", "v0",
                *extra_args]
        with patch.object(snapshot, "ROOT_DIR", root), patch.dict(os.environ, env, clear=True), \
                patch.object(sys, "argv", argv), patch.object(snapshot, "evaluate_snapshot") as evaluate:
            snapshot.main()
        return evaluate.call_args.kwargs["sonar_token"]

    def test_snapshot_loads_token_from_project_env(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text('UNRELATED_KEY=ignored\nexport SONAR_TOKEN="test_token" # local\n')
            self.assertEqual(self.invoke_snapshot(root, {}), "test_token")

    def test_explicit_token_and_environment_override_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("SONAR_TOKEN=file_token\n")
            self.assertEqual(self.invoke_snapshot(root, {"SONAR_TOKEN": "env_token"}), "env_token")
            self.assertEqual(self.invoke_snapshot(root, {"SONAR_TOKEN": "env_token"},
                                                  ["--sonar-token", "cli_token"]), "cli_token")

    def test_dotenv_is_optional(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(self.invoke_snapshot(Path(tmp), {}), "")

    def test_batch_uses_the_project_dotenv_for_every_stage(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("SONAR_TOKEN=batch_token\n")
            runs = root / "runs"
            runs.mkdir()
            (runs / "metadata.json").write_text(json.dumps({
                "model_slug": "fixture", "scenario_id": "S1_desk_lamp", "repetition": 1,
            }))
            argv = ["evaluate_all.py", "--runs-dir", str(runs), "--results-dir", str(root / "results")]
            with patch.object(batch, "ROOT_DIR", root), patch.dict(os.environ, {}, clear=True), \
                    patch.object(sys, "argv", argv), patch.object(sys, "stdout", io.StringIO()), \
                    patch.object(batch, "evaluate_snapshot") as evaluate:
                batch.main()
            self.assertEqual([call.kwargs["sonar_token"] for call in evaluate.call_args_list], ["batch_token"] * 3)
