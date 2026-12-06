import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from handoff_a_to_b import make_handoff


def artifact(path, root, job_id):
    data = path.read_bytes()
    return {
        "uri": f"artifact://{job_id}/{path.relative_to(root).as_posix()}",
        "sha256": hashlib.sha256(data).hexdigest(),
        "bytes": len(data),
    }


class HandoffTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.sha = "a" * 40
        self.job = "job-example"
        self.trace = "trace-example"
        self.data = {"commit": self.sha, "findings": []}
        inner = self.root / "incremental-report.json"
        inner.write_text(json.dumps(self.data) + "\n")
        stage = {
            "schema_version": "e11e12-1",
            "kind": "incremental-check",
            "status": "SUCCEEDED",
            "commit": self.sha,
            "job_id": self.job,
            "trace_id": self.trace,
            "execution_image_id": "sha256:" + "c" * 64,
            "data": self.data,
            "artifacts": [artifact(inner, self.root, self.job)],
        }
        stage_path = self.root / "incremental-check.json"
        stage_path.write_text(json.dumps(stage) + "\n")
        result = {
            "schema_version": "e11e12-1",
            "status": "SUCCEEDED",
            "target_commit": self.sha,
            "job_id": self.job,
            "trace_id": self.trace,
            "stages": [
                {"name": "incremental-check", "artifact": artifact(stage_path, self.root, self.job)}
            ],
        }
        self.result_path = self.root / "result.json"
        self.result_path.write_text(json.dumps(result) + "\n")

    def test_live_a_report_becomes_b_input_with_provenance(self):
        handoff = make_handoff(self.result_path, self.sha)
        self.assertEqual(handoff["kind"], "fixed-md")
        self.assertEqual(handoff["data"]["commit"], self.sha)
        self.assertEqual(handoff["source_report"]["job_id"], self.job)
        self.assertEqual(handoff["source_report"]["trace_id"], self.trace)
        self.assertEqual(handoff["source_report"]["sha256"], artifact(
            self.root / "incremental-check.json", self.root, self.job)["sha256"])
        self.assertEqual(handoff["execution_image_id"], "sha256:" + "c" * 64)

    def test_changed_inner_artifact_is_rejected(self):
        (self.root / "incremental-report.json").write_text('{"findings": ["changed"]}\n')
        with self.assertRaisesRegex(ValueError, "hash or size mismatch"):
            make_handoff(self.result_path, self.sha)

    def test_envelope_data_mismatch_with_original_report_is_rejected(self):
        stage_path = self.root / "incremental-check.json"
        stage = json.loads(stage_path.read_text())
        stage["data"]["findings"] = [{"type": "MISSING", "target": "changed.o", "dependency": "x.h"}]
        stage_path.write_text(json.dumps(stage) + "\n")
        # Refresh the outer manifest SHA: the envelope itself remains internally valid.
        result = json.loads(self.result_path.read_text())
        result["stages"][0]["artifact"] = artifact(stage_path, self.root, self.job)
        self.result_path.write_text(json.dumps(result) + "\n")
        with self.assertRaisesRegex(ValueError, "differs from original incremental report"):
            make_handoff(self.result_path, self.sha)

    def test_other_target_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "another target commit"):
            make_handoff(self.result_path, "b" * 40)

    def test_report_envelope_tamper_is_rejected_by_original_stage_sha(self):
        stage_path = self.root / "incremental-check.json"
        stage_path.write_text(stage_path.read_text() + " ")
        with self.assertRaisesRegex(ValueError, "hash or size mismatch"):
            make_handoff(self.result_path, self.sha)


if __name__ == "__main__":
    unittest.main()
