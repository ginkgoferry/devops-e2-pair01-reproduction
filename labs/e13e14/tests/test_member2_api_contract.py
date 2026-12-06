import hashlib
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "labs/e11e12"))
import server


class Member2APIContractTests(unittest.TestCase):
    def setUp(self):
        self.data_root = ROOT / "data"
        self.data_root.mkdir(exist_ok=True)
        self.sandbox = Path(tempfile.mkdtemp(prefix="member2-api-", dir=self.data_root))
        self.repo = self.sandbox / "repo"
        self.repo.mkdir()
        self.candidate = self.sandbox / "candidate.Dockerfile"
        self.candidate.write_text("FROM scratch\n")
        self.report = self.sandbox / "fixed-md.json"
        self.report.write_text(json.dumps({
            "schema_version": "e11e12-1", "kind": "fixed-md", "status": "SUCCEEDED",
            "commit": "a" * 40, "data": {"commit": "a" * 40},
            "source_report": {"job_id": "a-job", "trace_id": "a-trace",
                "uri": "artifact://a-job/incremental-check.json", "sha256": "b" * 64},
        }))
        self.input = {
            "mode": "e11-b", "repo": str(self.repo), "base": "a" * 40,
            "target": "a" * 40, "candidate": str(self.candidate),
            "fixed_report": str(self.report),
            "fixed_report_sha256": hashlib.sha256(self.report.read_bytes()).hexdigest(),
        }
        self.store = server.Store(self.sandbox / "jobs")
        self.addCleanup(self.store.pool.shutdown)
        self.addCleanup(shutil.rmtree, self.sandbox, True)

    def test_e11_b_requires_fixed_report_sha256(self):
        request = dict(self.input)
        request.pop("fixed_report_sha256")
        with self.assertRaisesRegex(ValueError, "fixed_report_sha256"):
            self.store.submit(request, "missing-hash")

    def test_idempotency_reuses_job_and_rejects_changed_input(self):
        self.store.pool.submit = lambda *args, **kwargs: None
        first = self.store.submit(self.input, "same-input")
        repeated = self.store.submit(dict(self.input), "same-input")
        self.assertEqual(first["job_id"], repeated["job_id"])
        changed = dict(self.input, fixed_report_sha256="c" * 64)
        with self.assertRaisesRegex(ValueError, "IDEMPOTENCY_CONFLICT"):
            self.store.submit(changed, "same-input")


if __name__ == "__main__":
    unittest.main()
