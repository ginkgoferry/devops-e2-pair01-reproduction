"""Evidence tampering regressions and isolated E6 input compatibility."""
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / 'scripts'))
import verify_e6_b_evidence as checker


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        for iteration in ['iter-01', 'iter-02']:
            folder = self.root / iteration
            folder.mkdir()
            for name in ['Dockerfile', 'build-stdout.log', 'build-stderr.log']:
                (folder / name).write_text('')
        (self.root / 'iter-01/build-stderr.log').write_text('#7 0.15 /bin/sh: 1: make: not found\n')
        candidate = BASE / 'fixtures/ci-candidates/DeepSeek-E5.original.Dockerfile'
        shutil.copyfile(candidate, self.root / 'iter-02/Dockerfile')
        image = 'sha256:' + 'b' * 64
        (self.root / 'iter-02/image-inspect.json').write_text(json.dumps([{'Id': image}]))
        project = self.root / 'project'
        shutil.copytree(BASE / 'fixtures/e6-draft', project)
        (self.root / 'verify.log').write_text('hello E3\n')
        (self.root / 'verify-stderr.log').write_text('')
        self.report = {
            'status': 'SUCCEEDED', 'trace_id': 'test',
            'candidate_sha256': hashlib.sha256(candidate.read_bytes()).hexdigest(),
            'input_sha256': {p.relative_to(project).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                             for p in project.rglob('*') if p.is_file()},
            'attempts': [{'iteration': 1, 'build_exit_code': 1, 'failure_class': 'MISSING_MAKE'},
                         {'iteration': 2, 'build_exit_code': 0, 'image_id': image}],
            'verification': {'command': ['docker', 'run', '--rm', '--network', 'none', '--cpus', '1',
                                          '--memory', '128m', '--pids-limit', '64', '--cidfile', '/remote/cid', image],
                             'exit_code': 0, 'expected_output': 'hello E3', 'actual_output': 'hello E3\n',
                             'output_matches': True}}

    def verify(self):
        (self.root / 'result.json').write_text(json.dumps(self.report))
        return checker.verify(self.root)

    def test_complete_saved_evidence_passes(self):
        self.assertTrue(self.verify()['passed'])

    def test_different_runtime_image_rejected(self):
        self.report['verification']['command'][-1] = 'sha256:' + 'c' * 64
        with self.assertRaisesRegex(ValueError, 'IDs differ'):
            self.verify()

    def test_network_and_resource_tampering_rejected(self):
        for flag in ['--network', '--memory', '--cpus', '--pids-limit']:
            with self.subTest(flag=flag):
                command = self.report['verification']['command']
                index = command.index(flag) + 1
                saved = command[index]
                command[index] = 'changed'
                with self.assertRaisesRegex(ValueError, 'isolation'):
                    self.verify()
                command[index] = saved

    def test_omitted_input_hash_is_rejected(self):
        self.report['input_sha256'].pop('main.c')
        with self.assertRaisesRegex(ValueError, 'complete project'):
            self.verify()

    def test_candidate_tampering_is_rejected(self):
        (self.root / 'iter-02/Dockerfile').write_text('changed candidate')
        with self.assertRaisesRegex(ValueError, 'Candidate hash'):
            self.verify()

    def test_echoed_shell_error_in_instruction_is_rejected(self):
        (self.root / 'iter-01/build-stderr.log').write_text('RUN echo "/bin/sh: 1: make: not found" && exit 42\n')
        with self.assertRaisesRegex(ValueError, 'saved logs'):
            self.verify()

    def test_missing_raw_log_rejected(self):
        (self.root / 'iter-02/build-stderr.log').unlink()
        with self.assertRaisesRegex(ValueError, 'Missing raw artifact'):
            self.verify()

    def test_timeout_cannot_be_claimed_success(self):
        self.report['verification']['timed_out'] = True
        with self.assertRaisesRegex(ValueError, 'timed out'):
            self.verify()

    def test_mutated_program_output_rejected(self):
        (self.root / 'verify.log').write_text('different\n')
        with self.assertRaisesRegex(ValueError, 'output'):
            self.verify()


class E6InputTests(unittest.TestCase):
    def test_original_replay_matches_e6_fixture(self):
        spec = importlib.util.spec_from_file_location('e6_autobuild', BASE / 'services/draft/draft/autobuild.py')
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        broken = (BASE / 'fixtures/e6-draft/Dockerfile.broken').read_text()
        candidate = (BASE / 'fixtures/ci-candidates/DeepSeek-E5.original.Dockerfile').read_text()
        baseline = module.prepare_candidate(broken, candidate)
        self.assertTrue(baseline.startswith('FROM python:3.13-slim@sha256:70729b46'))
        self.assertIn('RUN make\n', baseline)
