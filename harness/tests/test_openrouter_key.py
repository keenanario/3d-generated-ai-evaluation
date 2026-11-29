import io
import os
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from unittest.mock import patch

from harness import run_experiment


class OpenRouterKeyTest(unittest.TestCase):
    def run_main(self, root, env):
        with patch.object(run_experiment, "ROOT_DIR", root), \
                patch.dict(os.environ, env, clear=True), \
                patch.object(sys, "argv", ["run_experiment.py"]), \
                patch.object(run_experiment, "reap_stale_run_processes"), \
                patch.object(run_experiment, "get_openrouter_usage_usd", return_value=None) as usage, \
                patch.object(run_experiment, "run_trajectory") as trajectory:
            run_experiment.main()
        return usage.call_args.args[0], trajectory.call_args.args[4]

    def test_run_uses_project_dotenv_without_export(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text(
                'UNRELATED_KEY=ignored\nexport OPENROUTER_API_KEY="fixture_key" # local\n',
                encoding="utf-8",
            )
            with redirect_stdout(io.StringIO()):
                self.assertEqual(self.run_main(root, {}), ("fixture_key", "fixture_key"))

    def test_exported_key_takes_precedence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".env").write_text("OPENROUTER_API_KEY=file_key\n", encoding="utf-8")
            with redirect_stdout(io.StringIO()):
                self.assertEqual(
                    self.run_main(root, {"OPENROUTER_API_KEY": "exported_key"}),
                    ("exported_key", "exported_key"),
                )

    def test_missing_key_reports_where_to_set_it(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as output:
            with self.assertRaises(SystemExit) as error:
                self.run_main(Path(tmp), {})
            self.assertEqual(error.exception.code, 1)
            self.assertIn("OPENROUTER_API_KEY", output.getvalue())
            self.assertIn(".env", output.getvalue())

    def test_malformed_assignment_does_not_print_key(self):
        with tempfile.TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()) as output:
            root = Path(tmp)
            (root / ".env").write_text('OPENROUTER_API_KEY="sensitive_fixture\n', encoding="utf-8")
            with self.assertRaises(SystemExit) as error:
                self.run_main(root, {})
            self.assertEqual(error.exception.code, 1)
            self.assertIn("OPENROUTER_API_KEY", output.getvalue())
            self.assertNotIn("sensitive_fixture", output.getvalue())
