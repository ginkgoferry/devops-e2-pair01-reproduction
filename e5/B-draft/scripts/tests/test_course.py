"""E5提示完整性、错误判定和个人入口回归。"""
import json
import importlib.util
from unittest.mock import patch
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
            root = Path(directory).resolve()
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


class E5EntryTests(unittest.TestCase):
    def test_real_shell_error_reaches_prompt_generation_from_script_directory(self):
        spec = importlib.util.spec_from_file_location('course_lab', BASE / 'scripts/lab_cloud.py')
        lab = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(lab)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory).resolve()
            for name in ['scripts', 'services/draft/draft', 'fixtures/draft', 'fixtures/ci-candidates']:
                (root / name).mkdir(parents=True)
            for name in ['smoke.py', '__init__.py']:
                shutil.copy(BASE / 'services/draft/draft' / name, root / 'services/draft/draft' / name)
            shutil.copy(BASE / 'scripts/prepare_e5_prompts.py', root / 'scripts/prepare_e5_prompts.py')
            (root / 'fixtures/draft/README.md').write_text('sample readme')
            (root / 'fixtures/draft/Dockerfile.broken').write_text('FROM original\nRUN make\n')
            (root / 'fixtures/ci-candidates/DeepSeek-E5.Dockerfile').write_text('FROM pinned\n')
            subprocess.run(['git', 'init', '-q'], cwd=root, check=True)
            for key, value in [('user.name', '241051006'), ('user.email', '241051006@localhost')]:
                subprocess.run(['git', 'config', key, value], cwd=root, check=True)
            subprocess.run(['git', 'add', '.'], cwd=root, check=True)
            subprocess.run(['git', 'commit', '-qm', 'fixture'], cwd=root, check=True)

            def fake_execute(command, folder, timeout=1800):
                folder.mkdir(parents=True)
                if command[:2] == ['docker', 'build']:
                    (folder / 'stdout.log').write_text('')
                    (folder / 'stderr.log').write_text('#8 0.1 /bin/sh: 1: make: not found\n')
                    return 1
                return 0

            with patch.object(lab, 'ROOT', root), patch.object(lab, 'execute', fake_execute), patch.object(lab.sys, 'platform', 'linux'):
                self.assertEqual(lab.main(['e5', '--out', 'work/e5']), 0)
            prompt = root / 'work/e5/iter-01/prompt-error-driven.txt'
            self.assertIn('exactly three numbered candidate', prompt.read_text())


if __name__ == '__main__':
    unittest.main()
