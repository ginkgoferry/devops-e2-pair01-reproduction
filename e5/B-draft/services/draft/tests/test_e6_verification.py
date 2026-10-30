"""Leader-owned runtime verification boundaries; Docker is stubbed here."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from draft import autobuild

IMAGE = 'sha256:' + 'b' * 64


class E6VerificationTests(unittest.TestCase):
    def exercise(self, output='hello E3\n', code=0, timeout=False, image=IMAGE):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.report = {}
        def execute(command, stdout, stderr, seconds):
            Path(stdout).write_text(output)
            Path(stderr).write_text('runtime diagnostic')
            if timeout:
                raise TimeoutError('test runtime timeout')
            return code
        with patch.object(autobuild, 'execute', side_effect=execute) as mocked:
            self.command = mocked
            autobuild.verify_built_image(image, self.root, self.report, 'hello E3', 17)
        return self.report['verification']

    def test_immutable_image_and_all_resource_flags(self):
        result = self.exercise()
        self.assertEqual(result['command'], ['docker', 'run', '--rm', '--network', 'none',
                         '--cpus', '1', '--memory', '128m', '--pids-limit', '64',
                         '--cidfile', str(self.root / 'verify-container-id.txt'), IMAGE])
        self.assertEqual(self.command.call_args.args[-1], 17)
        self.assertFalse(result['timed_out'])

    def test_mutable_tag_and_malformed_id_rejected_before_execution(self):
        for image in ['candidate:latest', '--privileged', 'sha256:abc', None]:
            with self.subTest(image=image), patch.object(autobuild, 'execute') as execute:
                with self.assertRaisesRegex(ValueError, 'immutable image ID'):
                    autobuild.verify_built_image(image, Path('.'), {}, 'hello E3', 17)
                execute.assert_not_called()

    def test_timeout_retains_partial_output_command_and_exit(self):
        with self.assertRaises(TimeoutError):
            self.exercise(output='partial output', timeout=True)
        result = self.report['verification']
        self.assertTrue(result['timed_out'])
        self.assertEqual(result['exit_code'], 124)
        self.assertEqual(result['actual_output'], 'partial output')
        self.assertEqual(result['command'][-1], IMAGE)

    def test_whitespace_is_not_silently_accepted(self):
        with self.assertRaisesRegex(ValueError, 'verification failed'):
            self.exercise(output='hello E3 \n')
        self.assertFalse(self.report['verification']['output_matches'])

    def test_correct_output_still_fails_on_runtime_exit(self):
        with self.assertRaisesRegex(ValueError, 'verification failed'):
            self.exercise(code=137)
        self.assertTrue(self.report['verification']['output_matches'])
        self.assertEqual(self.report['verification']['exit_code'], 137)
