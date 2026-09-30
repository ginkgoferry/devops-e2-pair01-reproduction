"""Verify manifest replay cannot report failed commands as successful evidence."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).with_name("verify.py")


class ReplayTests(unittest.TestCase):
    def replay(self, step):
        with tempfile.TemporaryDirectory(prefix="e3-replay-test-") as directory:
            root = Path(directory)
            manifest = root / "manifest.json"
            manifest.write_text(json.dumps({"sample_id": "runner-test", "source_version": "v1",
                                            "provenance": "RUNNER_TEST", "steps": [step]}))
            result = subprocess.run([sys.executable, str(SCRIPT), "--manifest", str(manifest),
                                     "--output", str(root / "evidence")],
                                    capture_output=True, text=True)
            summary = json.loads((root / "evidence" / "summary.json").read_text())
            return result.returncode, summary["status"]

    def test_matching_output_passes(self):
        self.assertEqual(self.replay({"argv": [sys.executable, "-c", "print('hello')"],
                                     "expected_exit": 0, "expected_stdout": "hello\n"}),
                         (0, "PASSED"))

    def test_incorrect_output_fails(self):
        self.assertEqual(self.replay({"argv": [sys.executable, "-c", "print('wrong')"],
                                     "expected_exit": 0, "expected_stdout": "hello\n"}),
                         (1, "FAILED"))

    def test_missing_command_is_not_expected_build_failure(self):
        self.assertEqual(self.replay({"argv": ["e3-command-does-not-exist"],
                                     "expected_exit": "nonzero"}), (1, "FAILED"))

    def test_timeout_is_not_expected_build_failure(self):
        self.assertEqual(self.replay({"argv": [sys.executable, "-c", "import time; time.sleep(2)"],
                                     "expected_exit": "nonzero", "timeout_seconds": 0.05}),
                         (1, "FAILED"))

    def test_missing_artifact_fails(self):
        self.assertEqual(self.replay({"argv": [sys.executable, "-c", "pass"], "expected_exit": 0,
                                     "expected_files": ["missing-app"]}), (1, "FAILED"))


if __name__ == "__main__":
    unittest.main()
