"""Verify manifest replay cannot report failed commands as successful evidence."""

import json
from contextlib import redirect_stdout
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from clib_baseline import check_configure, replace_once
from verify import Recorder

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


class ClibPredicateTests(unittest.TestCase):
    def configure(self, exit_code, output, new_behavior):
        with tempfile.TemporaryDirectory(prefix="e3-clib-predicate-test-") as directory:
            root = Path(directory)
            evidence = root / "evidence"
            evidence.mkdir()
            executable = root / "clib-configure"
            executable.write_text(f"#!{sys.executable}\nimport sys\n"
                                  f"sys.stdout.write({output!r})\nsys.exit({exit_code})\n")
            executable.chmod(0o700)
            recorder = Recorder(evidence)
            with redirect_stdout(io.StringIO()):
                check_configure(recorder, "predicate", root, root, new_behavior)

    def test_original_behavior_requires_exit_zero(self):
        self.configure(0, "configured 0 packages\n", False)
        with self.assertRaises(RuntimeError):
            self.configure(42, "configured 0 packages\n", False)

    def test_new_behavior_requires_exact_exit(self):
        self.configure(244, "", True)
        for code in (0, 42, 127):
            with self.subTest(code=code), self.assertRaises(RuntimeError):
                self.configure(code, "", True)

    def test_new_behavior_rejects_old_output(self):
        with self.assertRaises(RuntimeError):
            self.configure(244, "configured 0 packages\n", True)

    def test_replacement_requires_exactly_one_occurrence(self):
        with tempfile.TemporaryDirectory(prefix="e3-replacement-test-") as directory:
            path = Path(directory) / "sample.c"
            for text in ("no matching value", "old old"):
                path.write_text(text)
                with self.assertRaises(ValueError):
                    replace_once(path, "old", "new")
                self.assertEqual(path.read_text(), text)
            path.write_text("old")
            replace_once(path, "old", "new")
            self.assertEqual(path.read_text(), "new")


if __name__ == "__main__":
    unittest.main()
