"""Candidate comparison and explicit manual build/verify evidence regressions."""
import importlib.util
import json
import hashlib
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(BASE / 'scripts'))
import manual_e5
import review_e5_candidates as review

PIN = 'FROM python:3.13-slim@sha256:' + 'a' * 64
BASELINE = PIN + '\nWORKDIR /work\nCOPY main.c Makefile ./\nRUN make\nCMD ["./hello"]\n'
CANDIDATE = BASELINE.replace('RUN make', 'RUN apt-get update && apt-get install -y build-essential\nRUN make')
IMAGE = 'sha256:' + 'b' * 64


class ReviewTests(unittest.TestCase):
    def candidates(self, texts):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        paths = []
        for i, text in enumerate(texts):
            p = Path(temp.name) / str(i)
            p.write_text(text)
            paths.append(p)
        return paths

    def test_r2_folds_continuations_but_keeps_raw_hashes(self):
        folded = CANDIDATE.replace(' && apt-get', ' \\\n    && apt-get')
        paths = self.candidates([CANDIDATE, folded, CANDIDATE.replace('build-essential', 'make gcc')])
        result = review.review(BASELINE, paths)
        self.assertNotEqual(result['candidates'][0]['sha256'], result['candidates'][1]['sha256'])
        self.assertEqual(result['candidates'][0]['normalized_sha256'], result['candidates'][1]['normalized_sha256'])
        self.assertEqual(result['r2_eligible_groups'][0]['count'], 2)
        self.assertIsNone(result['selected_candidate'])
        # RUN make already in the baseline is not counted as a repair keyword hit.
        self.assertEqual(result['candidates'][0]['r3_added_instruction_matches'], [])
        self.assertTrue(result['candidates'][0]['dependency_hint_build_essential'])

    def test_windows_line_endings_keep_actual_raw_file_hash(self):
        paths = self.candidates([CANDIDATE] * 3)
        paths[1].write_bytes(CANDIDATE.replace('\n', '\r\n').encode())
        rows = review.review(BASELINE, paths)['candidates']
        self.assertEqual(rows[1]['sha256'], hashlib.sha256(paths[1].read_bytes()).hexdigest())
        self.assertNotEqual(rows[0]['sha256'], rows[1]['sha256'])
        self.assertEqual(rows[0]['normalized_sha256'], rows[1]['normalized_sha256'])

    def test_r1_excludes_normalized_previously_built_candidates(self):
        paths = self.candidates([CANDIDATE] * 3)
        result = review.review(BASELINE, paths)
        key = result['candidates'][0]['normalized_sha256']
        result = review.review(BASELINE, paths, [key])
        self.assertEqual(result['r2_eligible_groups'], [])
        self.assertTrue(all(c['r1_previously_built'] for c in result['candidates']))

    def test_changed_from_and_missing_command_are_visible(self):
        paths = self.candidates([CANDIDATE.replace(PIN, 'FROM ubuntu:24.04'),
                                 CANDIDATE.replace('RUN make\n', ''), CANDIDATE])
        rows = review.review(BASELINE, paths)['candidates']
        self.assertFalse(rows[0]['same_from'])
        self.assertFalse(rows[1]['project_instructions_preserved'])
        self.assertTrue(rows[2]['project_instructions_preserved'])


class ManualTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        (self.root / 'scripts').mkdir()
        shutil.copy(BASE / 'scripts/record_run.py', self.root / 'scripts/record_run.py')
        (self.root / '.gitignore').write_text('work/\n')
        for args in [['init','-q'], ['config','user.name','241051006'], ['config','user.email','241051006@localhost'], ['add','.'], ['commit','-qm','fixture']]:
            subprocess.run(['git', *args], cwd=self.root, check=True)
        self.project = self.root / 'work/initial/project'
        self.project.mkdir(parents=True)
        (self.project / 'main.c').write_text('int main() {}')
        self.candidate = self.root / 'work/candidate.Dockerfile'
        self.candidate.write_text(CANDIDATE)
        self.calls = []
        self.mode = 'ok'

    def execute(self, cmd, folder, timeout=1800):
        self.calls.append(cmd)
        folder.mkdir(parents=True)
        code, text = 0, ''
        if cmd[:2] == ['docker','build']:
            if self.mode == 'build-fail': code = 42
        elif cmd[:3] == ['docker','image','inspect']:
            text = IMAGE + '\n'
        else:
            text = 'wrong output\n' if self.mode == 'wrong-output' else 'hello E3\n'
            if self.mode == 'timeout': code = 124
        (folder / 'stdout.log').write_text(text)
        (folder / 'stderr.log').write_text('')
        (folder / 'exit-code.json').write_text(json.dumps({'exit_code': code}))
        (folder / 'command.json').write_text(json.dumps(cmd))
        return code

    def call(self, argv):
        with patch.object(manual_e5, 'ROOT', self.root), patch.object(manual_e5, 'execute', self.execute), patch.object(manual_e5.sys, 'platform', 'linux'):
            return manual_e5.main(argv)

    def build(self):
        return self.call(['build','--candidate',str(self.candidate),'--project',str(self.project),'--out','work/build'])

    def test_build_snapshots_inputs_and_verify_uses_same_immutable_id(self):
        self.assertEqual(self.build(), 0)
        saved = json.loads((self.root / 'work/build/result.json').read_text())
        self.assertEqual(saved['normalized_candidate_sha256'], review.digest('\n'.join(review.instructions(CANDIDATE))))
        self.candidate.write_text('changed after build')
        self.assertEqual((self.root / 'work/build/Dockerfile').read_text(), CANDIDATE)
        self.assertEqual(self.call(['verify','--build','work/build','--out','work/verify']), 0)
        self.assertEqual(self.calls[-1][-1], IMAGE)
        self.assertEqual(self.calls[-1][self.calls[-1].index('--network')+1], 'none')
        self.assertTrue(json.loads((self.root / 'work/verify/result.json').read_text())['passed'])

    def test_build_failure_does_not_inspect_or_allow_verification(self):
        self.mode = 'build-fail'
        self.assertEqual(self.build(), 1)
        self.assertEqual(len(self.calls), 1)
        with self.assertRaises(SystemExit):
            self.call(['verify','--build','work/build','--out','work/verify'])
        self.assertFalse((self.root / 'work/verify').exists())

    def test_wrong_output_and_timeout_are_failures(self):
        self.assertEqual(self.build(), 0)
        for mode in ['wrong-output','timeout']:
            self.mode = mode
            self.assertEqual(self.call(['verify','--build','work/build','--out','work/'+mode]), 1)

    def test_existing_evidence_is_not_overwritten(self):
        self.assertEqual(self.build(), 0)
        with self.assertRaises(ValueError):
            self.build()


if __name__ == '__main__':
    unittest.main()
