"""Independent expected checks for nested A handoffs and clib configuration."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from consumer import verify_handoff
from clib_pipeline import check_request
from pipeline import Failure


class Member1AHandoff(unittest.TestCase):
    def test_nested_report_is_bound_and_tampering_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            target = 'a'*40
            payload = dict(schema_version='e8e10-1', commit=target, findings=[])
            nested = root/'C0/incremental-report.json'
            nested.parent.mkdir()
            raw = json.dumps(payload).encode()
            nested.write_bytes(raw)
            envelope = dict(schema_version='e11e12-1', kind='incremental-check',
                status='SUCCEEDED', commit=target, job_id='job-a', trace_id='trace-a', data=payload,
                artifacts=[dict(uri='artifact://job-a/C0/incremental-report.json',
                    sha256=hashlib.sha256(raw).hexdigest(), bytes=len(raw))])
            report = root/'envelope.json'
            report.write_text(json.dumps(envelope))
            digest = hashlib.sha256(report.read_bytes()).hexdigest()
            with patch('consumer.run', return_value=target):
                self.assertEqual(verify_handoff(root,target,report,digest,root)[1], payload)
                nested.write_bytes(raw+b' ')
                with self.assertRaises(Failure) as rejected:
                    verify_handoff(root,target,report,digest,root)
                self.assertEqual(rejected.exception.code,'ARTIFACT_HASH_MISMATCH')

    def test_clib_e12_requires_configuration_and_original_handoff(self):
        with tempfile.TemporaryDirectory() as tmp:
            broken = Path(tmp)/'Dockerfile.broken'
            broken.write_text('FROM python:3.13-slim\nRUN make clib-configure\n')
            request = dict(mode='e12', base='29b81162e796c6efa45d2ad42db8b191a04f771f',
                target='2e8f12fe76f21fb5f0fb09338f06743a17a7592e', broken_dockerfile=str(broken))
            with self.assertRaises(Failure) as rejected:
                check_request(request)
            self.assertEqual(rejected.exception.code,'A_ADAPTER_REQUIRED')
            request['a_handoff']='data/a/A_B_HANDOFF.json'
            with self.assertRaises(Failure) as rejected:
                check_request(request)
            self.assertEqual(rejected.exception.code,'CONFIGURATION_MISMATCH')
            request['configuration_id']='clib-posix-default'
            check_request(request)


if __name__ == '__main__':
    unittest.main()
