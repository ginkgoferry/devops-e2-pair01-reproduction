"""Report oracle mutation tests; Docker workflow is tested separately on host."""
import copy
from pathlib import Path
import sys
import unittest
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from e7_b_oracle import evaluate

IMAGE = 'sha256:' + 'a' * 64


def success():
    return {'status': 'SUCCEEDED', 'trace_id': 'test', 'attempts': [
        {'iteration': 1, 'build_exit_code': 1, 'failure_class': 'MISSING_MAKE'},
        {'iteration': 2, 'build_exit_code': 0, 'image_id': IMAGE}],
        'verification': {'command': ['docker', 'run', IMAGE], 'exit_code': 0,
                         'actual_output': 'hello E3\n', 'expected_output': 'hello E3', 'output_matches': True}}


class OracleTests(unittest.TestCase):
    def test_success_and_wrong_output_have_distinct_oracles(self):
        report = success()
        evaluate('success', 0, report)
        with self.assertRaises(ValueError): evaluate('wrong-output', 1, report)
        report.update(status='FAILED')
        report['verification'].update(expected_output='intentionally wrong output', output_matches=False)
        evaluate('wrong-output', 1, report)
        with self.assertRaises(ValueError): evaluate('success', 0, report)

    def test_baseline_infrastructure_is_not_expected_fault(self):
        for case in ['success', 'wrong-output', 'build-failed', 'runtime-timeout']:
            report = success()
            report['attempts'][0]['failure_class'] = 'INFRASTRUCTURE'
            with self.subTest(case=case), self.assertRaises(ValueError): evaluate(case, 1, report)

    def test_build_timeout_cannot_pass_as_runtime_timeout(self):
        report = success()
        report.update(status='TIMED_OUT', error='Docker client command exceeded 600s')
        report['attempts'][1].pop('build_exit_code')
        with self.assertRaisesRegex(ValueError, 'BUILD timed out'): evaluate('runtime-timeout', 1, report)

    def test_runtime_timeout_requires_actual_runtime_record_and_image(self):
        report = success()
        report.update(status='TIMED_OUT', error='Docker client command exceeded 1s')
        with self.assertRaises(ValueError): evaluate('runtime-timeout', 1, report)
        report['verification'].update(timed_out=True, exit_code=124)
        evaluate('runtime-timeout', 1, report)
        report['verification']['command'][-1] = 'sha256:' + 'b' * 64
        with self.assertRaises(ValueError): evaluate('runtime-timeout', 1, report)

    def test_changed_cmd_must_be_rejected_before_build(self):
        report = {'status': 'FAILED', 'error': 'Candidate changed required project/build/runtime instructions'}
        evaluate('invalid-candidate', 1, report)
        report['attempts'] = [{'iteration': 1}]
        with self.assertRaises(ValueError): evaluate('invalid-candidate', 1, report)

    def test_failed_build_must_not_have_verification(self):
        report = success()
        report.update(status='FAILED', error='Repair candidate build failed; inspect iter-02 logs')
        report['attempts'][1]['build_exit_code'] = 1
        with self.assertRaises(ValueError): evaluate('build-failed', 1, report)
        report.pop('verification')
        evaluate('build-failed', 1, report)

    def test_success_rejects_wrong_exit_output_and_image(self):
        for key, value in [('exit_code', 137), ('actual_output', 'wrong'), ('output_matches', False)]:
            report = success();report['verification'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError): evaluate('success', 0, report)
        report = success();report['verification']['command'][-1] = 'mutable:latest'
        with self.assertRaises(ValueError): evaluate('success', 0, report)

    def test_malformed_image_and_unknown_case_fail_closed(self):
        report = success();report['attempts'][1]['image_id'] = 'tag:latest'
        with self.assertRaises(ValueError): evaluate('success', 0, report)
        with self.assertRaises(ValueError): evaluate('other', 0, success())
