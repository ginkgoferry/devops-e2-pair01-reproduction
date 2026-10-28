"""E5提示完整性、错误判定和个人入口回归。"""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

BASE = Path(__file__).resolve().parents[2]


class PromptTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.iteration = self.root / 'iter-01'
        self.iteration.mkdir()
        (self.root / 'project').mkdir()
        (self.root / 'project/README.md').write_text('BUILD README CONTEXT')
        (self.iteration / 'Dockerfile').write_text('FROM pinned\nRUN make\n')
        (self.iteration / 'result-retry.json').write_text(json.dumps({'build_exit_code': 1}))
        (self.iteration / 'build-retry.log').write_text('#8 0.1 /bin/sh: 1: make: not found\n')

    def run_prompts(self):
        return subprocess.run([sys.executable, str(BASE / 'scripts/prepare_e5_prompts.py'),
                               '--run-dir', str(self.root)], capture_output=True, text=True)

    def test_three_candidates_and_context_are_preserved(self):
        result = self.run_prompts()
        self.assertEqual(result.returncode, 0, result.stderr)
        error = (self.iteration / 'prompt-error-driven.txt').read_text()
        context = (self.iteration / 'prompt-context-driven.txt').read_text()
        self.assertIn('exactly three numbered candidate', error)
        self.assertIn('RUN make', error)
        self.assertNotIn('BUILD README CONTEXT', error)
        self.assertIn('BUILD README CONTEXT', context)

    def test_printed_error_is_rejected(self):
        (self.iteration / 'build-retry.log').write_text('RUN echo "make: not found" && exit 42\nmake: not found\n')
        self.assertNotEqual(self.run_prompts().returncode, 0)
        self.assertFalse((self.iteration / 'prompt-error-driven.txt').exists())

    def test_timeout_is_not_used_as_model_input(self):
        (self.iteration / 'result-retry.json').write_text(json.dumps({'build_exit_code': 124}))
        self.assertNotEqual(self.run_prompts().returncode, 0)

    def test_different_existing_prompt_is_not_overwritten(self):
        prompt = self.iteration / 'prompt-error-driven.txt'
        prompt.write_text('previous run')
        self.assertNotEqual(self.run_prompts().returncode, 0)
        self.assertEqual(prompt.read_text(), 'previous run')


class StudentEntryTests(unittest.TestCase):
    def test_student_image_policy_and_exit_status_are_forwarded(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / 'scripts').mkdir()
            shutil.copy(BASE / 'scripts/course.py', root / 'scripts/course.py')
            (root / 'scripts/lab_cloud.py').write_text('import sys\nprint(repr(sys.argv[1:]))\nraise SystemExit(17)\n')
            for args in [['init','-q'], ['config','user.name','241051006']]:
                subprocess.run(['git',*args],cwd=root,check=True)
            result = subprocess.run([sys.executable, str(root / 'scripts/course.py'), 'doctor',
                                     '--min-mem-gib', '1.5', '--out', 'work/check'],cwd=root,
                                    capture_output=True,text=True)
            self.assertEqual(result.returncode,17)
            self.assertIn('course1027-draft:241051006',result.stdout)
            self.assertIn("'--min-mem-gib', '1.5'",result.stdout)
            bad = subprocess.run([sys.executable, str(root / 'scripts/course.py'), 'e5',
                                  '--min-mem-gib', '1.5'],cwd=root,capture_output=True,text=True)
            self.assertEqual(bad.returncode,2)


if __name__ == '__main__':
    unittest.main()
