import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from evaluator.evaluate_snapshot import EVAL_DIR, SCENARIOS_DIR, VENV_PYTHON


@unittest.skipUnless(
    os.environ.get("WEB3D_INTEGRATION") and (shutil.which("gltf-validator") or shutil.which("gltf_validator")),
    "requires the RQ3 Python dependencies and glTF Validator",
)
class AssetEvaluationTest(unittest.TestCase):
    def test_missing_views_do_not_mark_a_valid_glb_as_failed(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            ref = SCENARIOS_DIR / "S1_desk_lamp/ref_assets/desk_lamp_ref.glb"
            out = tmp / "report.json"
            result = subprocess.run([
                str(VENV_PYTHON) if VENV_PYTHON.is_file() else sys.executable,
                str(EVAL_DIR / "rq3_3d_assets/eval_3d.py"), "--scenario", "S1_desk_lamp",
                "--gen-glb", str(ref), "--ref-glb", str(ref), "--ref-views", str(tmp / "absent"),
                "--output", str(out),
            ], capture_output=True, text=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr)
            report = json.loads(out.read_text())
            self.assertTrue(report["asset_generation_success"])
            self.assertEqual(report["gltf_validation"]["num_errors"], 0)
            self.assertEqual(report["geometry"]["geometry_compliance_pct"], 100.0)
            self.assertIsNone(report["visual"])
            self.assertIn("FileNotFoundError", report["errors"]["visual"])
