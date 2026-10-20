import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(name, BASE / "scripts" / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ScannerTests(unittest.TestCase):
    def test_fake_key_detected_masked_and_removed(self):
        self.assertTrue(load("secret_selftest").selftest()["passed"])

    def test_missing_history_fails_closed(self):
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run([sys.executable, str(BASE / "scripts/secret_scan.py"),
                                     directory, "--history"], capture_output=True)
        self.assertEqual(result.returncode, 2)

    def test_image_inspection_failure_fails_closed(self):
        scanner = load("secret_scan")
        with tempfile.TemporaryDirectory() as directory, \
                patch.object(sys, "argv", ["scan", directory, "--image", "missing"]), \
                patch.object(scanner, "git", return_value=subprocess.CompletedProcess([], 1, "", "")), \
                patch.object(scanner.subprocess, "run", return_value=subprocess.CompletedProcess([], 1, "", "secret")):
            with self.assertRaises(RuntimeError):
                scanner.main()

    def test_history_finds_removed_fake_key(self):
        scanner = load("secret_scan")
        fake = "sk-" + "historyfixture01234567890123"
        hits = scanner.scan_text("-" + fake, "git-history")
        self.assertTrue(hits)
        self.assertNotIn(fake, "".join(hits))


class DoctorTests(unittest.TestCase):
    def test_nonfinite_memory_argument_rejected(self):
        for value in ("nan", "inf", "0", "-1"):
            result = subprocess.run([sys.executable, str(BASE / "scripts/doctor.py"),
                                     "--min-mem-gib", value], capture_output=True)
            self.assertEqual(result.returncode, 2)

    def test_failed_tool_is_recorded_and_fails(self):
        doctor = load("doctor")
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "env.json"
            with patch.object(sys, "argv", ["doctor", "--out", str(output)]), \
                    patch.object(doctor.platform, "system", return_value="Linux"), \
                    patch.object(doctor, "memory_gib", return_value=8), \
                    patch.object(doctor, "command", return_value=(127, "unavailable")), \
                    patch("builtins.print"):
                with self.assertRaises(SystemExit) as error:
                    doctor.main()
            self.assertEqual(error.exception.code, 1)
            result = json.loads(output.read_text(encoding="utf-8"))
            self.assertIn("docker 不可用", result["problems"])


if __name__ == "__main__":
    unittest.main()
