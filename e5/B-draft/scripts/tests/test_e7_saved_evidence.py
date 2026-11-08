"""Offline verifier regression using real saved fixture layout, no Docker."""
import csv
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from verify_e7_b_evidence import verify, CASES


class SavedEvidenceTests(unittest.TestCase):
    def fixture(self):
        temp = tempfile.TemporaryDirectory(); self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        rows = [{'case': c, 'passed': True, 'exit_code': 0 if c in ['unit-tests', 'success'] else 1} for c in CASES]
        (root / 'gate-result.json').write_text(json.dumps({'passed': True, 'cases': rows}))
        with (root / 'results.csv').open('w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['case', 'passed', 'exit_code']);writer.writeheader();writer.writerows(rows)
        for case in CASES[1:]:
            d = root / case;d.mkdir()
            for n in ['command.json', 'stdout.log', 'stderr.log']: (d / n).write_text('{}')
            if case != 'invalid-candidate':
                (d / 'evidence').mkdir();(d / 'evidence/result.json').write_text('{}')
        d = root / 'runtime-timeout'
        (d / 'fault-injection.json').write_text(json.dumps({'delay_seconds': 10, 'verify_timeout_seconds': 1}))
        (d / 'evidence/cleanup-check').mkdir();(d / 'evidence/cleanup-check/stderr.log').write_text('No such container')
        return root

    def test_complete_layout_and_csv_pass(self):
        with patch('verify_e7_b_evidence.evaluate'):
            self.assertTrue(verify(self.fixture())['passed'])

    def test_csv_tampering_fails(self):
        root = self.fixture();p = root / 'results.csv';p.write_text(p.read_text().replace('success,True,0', 'success,True,1'))
        with self.assertRaisesRegex(ValueError, 'CSV'): verify(root)

    def test_missing_cleanup_proof_fails(self):
        root = self.fixture();(root / 'runtime-timeout/evidence/cleanup-check/stderr.log').write_text('permission denied')
        with patch('verify_e7_b_evidence.evaluate'), self.assertRaisesRegex(ValueError, 'removal'): verify(root)

    def test_cli_report_mismatch_fails(self):
        root = self.fixture();(root / 'success/evidence/result.json').write_text('{"modified":true}')
        with patch('verify_e7_b_evidence.evaluate'), self.assertRaisesRegex(ValueError, 'differs'): verify(root)

class LiveArtifactChecks(unittest.TestCase):
    def test_timeout_case_still_checks_cleanup_after_hash_inventory(self):
        import hashlib
        from run_e7_b_gate import check_artifacts
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'project').mkdir();(root / 'project/main.c').write_text('source')
            for it in ['iter-01', 'iter-02']:
                (root / it).mkdir()
                (root / it / 'build-stdout.log').write_text('')
                (root / it / 'build-stderr.log').write_text('/bin/sh: 1: make: not found')
            (root / 'iter-02/Dockerfile').write_text('candidate')
            (root / 'verify-container-id.txt').write_text('c' * 64)
            report = {'input_sha256': {'main.c': hashlib.sha256(b'source').hexdigest()},
                      'candidate_sha256': hashlib.sha256(b'candidate').hexdigest()}
            with patch('run_e7_b_gate.run_logged', return_value=0) as inspect:
                with self.assertRaisesRegex(ValueError, 'still exists'):
                    check_artifacts('runtime-timeout', root, report)
                inspect.assert_called_once()
