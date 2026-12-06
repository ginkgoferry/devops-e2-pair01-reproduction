import subprocess
import sys
import tempfile
import unittest
import hashlib
import secrets
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scan_runtime_logs.py"


class RuntimeLogScanTests(unittest.TestCase):
    def run_scan(self, path):
        return subprocess.run(
            [sys.executable, str(SCRIPT), str(path)],
            text=True,
            capture_output=True,
            check=False,
        )

    def test_secret_hit_then_cleaned_log(self):
        with tempfile.TemporaryDirectory(prefix="member2-c6-") as temp:
            log = Path(temp) / "run.log"
            fake_key = "sk" + "-" + secrets.token_urlsafe(28)
            original_hash = hashlib.sha256(log.read_bytes() if log.exists() else b"").hexdigest()
            log.write_text("temporary isolated scan token " + fake_key + "\n")
            injected_hash = hashlib.sha256(log.read_bytes()).hexdigest()
            hit = self.run_scan(log)
            self.assertEqual(hit.returncode, 1)
            self.assertIn("FOUND", hit.stdout)
            self.assertNotIn(fake_key, hit.stdout)
            log.unlink()
            self.assertFalse(log.exists())
            self.assertNotEqual(original_hash, injected_hash)
            log.write_text("status=SUCCEEDED error_code=null\n")
            clean = self.run_scan(log)
            self.assertEqual(clean.returncode, 0)
            self.assertIn("hits=0 errors=0", clean.stdout)
            self.assertNotIn(fake_key, log.read_text())

    def test_empty_scan_is_incomplete_not_pass(self):
        with tempfile.TemporaryDirectory() as temp:
            result = self.run_scan(Path(temp))
            self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
