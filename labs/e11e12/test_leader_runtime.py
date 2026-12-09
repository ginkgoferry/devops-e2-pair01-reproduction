"""Contracts for immutable runtime handoff and failure propagation."""
import json
import os
import subprocess
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import consumer
import image_runtime
import pipeline


class LeaderRuntimeContracts(unittest.TestCase):
    def test_mutable_or_malformed_image_reference_is_rejected(self):
        for value in ['course:latest', 'sha256:short', None, 12]:
            with self.subTest(value=value), self.assertRaises(pipeline.Failure) as context:
                image_runtime.immutable_image(value)
            self.assertEqual(context.exception.code, 'INVALID_IMAGE_ID')

    def test_host_checkout_is_explicit_and_absolute(self):
        with patch.dict(os.environ, {'E11E12_HOST_ROOT': '/host/student/checkout'}):
            self.assertEqual(image_runtime.host_root(), Path('/host/student/checkout'))
        with patch.dict(os.environ, {'E11E12_HOST_ROOT': 'relative'}):
            with self.assertRaises(pipeline.Failure) as context:
                image_runtime.host_root()
            self.assertEqual(context.exception.code, 'HOST_ROOT_REQUIRED')

    def test_runtime_evidence_cannot_escape_work(self):
        with self.assertRaises(pipeline.Failure) as context:
            image_runtime.ImageRuntime('sha256:' + 'a' * 64, pipeline.ROOT / 'data/out')
        self.assertEqual(context.exception.code, 'UNSAFE_RUNTIME_PATH')

    def test_draft_failure_stops_before_downstream_runtime(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            repo = root / 'repo'
            repo.mkdir()
            request = {'mode': 'e12', 'repo': str(repo), 'base': 'a' * 40,
                       'target': 'b' * 40, 'candidate': str(root / 'candidate')}
            with patch.object(pipeline, 'snapshot', side_effect=['a' * 40, 'b' * 40]), \
                 patch('draft_adapter.build', return_value={'status': 'FAILED', 'error': 'baseline failed'}), \
                 patch.object(image_runtime, 'ImageRuntime') as runtime:
                result = pipeline.execute(request, root / 'out')
            self.assertEqual(result['status'], 'FAILED')
            self.assertEqual(result['error']['code'], 'DRAFT_FAILED')
            self.assertEqual(result['stages'], [])
            runtime.assert_not_called()

    def test_consumer_rejects_wrong_execution_image_before_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            envelope = {'execution_image_id': 'sha256:' + 'a' * 64}
            with patch.object(consumer, 'verify_handoff', return_value=(envelope, {})):
                with self.assertRaises(pipeline.Failure) as context:
                    consumer.consume(root, 'b' * 40, root/'report', 'hash', root, root/'out',
                                     image_id='sha256:' + 'c' * 64)
            self.assertEqual(context.exception.code, 'IMAGE_MISMATCH')
            self.assertFalse((root / 'out').exists())

    def test_actual_container_image_mismatch_is_rejected_and_cleaned(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime = image_runtime.ImageRuntime.__new__(image_runtime.ImageRuntime)
            runtime.image_id = 'sha256:' + 'a' * 64
            runtime.evidence = Path(directory)
            runtime.host = Path('/host/checkout')
            runtime.records = []
            created = subprocess.CompletedProcess([], 0, 'b' * 64, '')
            removed = subprocess.CompletedProcess([], 0, '', '')
            info = [{'Image': 'sha256:' + 'c' * 64, 'HostConfig': {'NetworkMode': 'none', 'ReadonlyRootfs': True},
                     'Config': {'User': '1000:1000'}}]
            with patch.object(image_runtime, 'ROOT', Path(directory)), \
                 patch.object(image_runtime.subprocess, 'run', side_effect=[created, removed]) as commands, \
                 patch.object(image_runtime.subprocess, 'check_output', return_value=json.dumps(info).encode()):
                with self.assertRaises(pipeline.Failure) as context:
                    runtime.run('probe', {})
            self.assertEqual(context.exception.code, 'IMAGE_MISMATCH')
            self.assertTrue(runtime.records[0]['removed'])
            self.assertFalse(any(call.args[0][1:3] == ['start', '-a'] for call in commands.call_args_list))

    def test_restart_reclaims_matching_owner_and_preserves_other_containers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            runtime = root / 'runtime'
            for n, cid in enumerate(['a' * 64, 'b' * 64]):
                folder = runtime / str(n)
                folder.mkdir(parents=True)
                pipeline.save(folder / 'container.json', {'Id': cid})
            done = subprocess.CompletedProcess
            own = [{'Config': {'Labels': {'e11e12.owner': str(runtime)}}}]
            other = [{'Config': {'Labels': {'e11e12.owner': '/different/job/runtime'}}}]
            with patch.object(image_runtime.subprocess, 'run', side_effect=[
                    done([], 0, json.dumps(own), ''), done([], 0, '', ''),
                    done([], 0, json.dumps(other), '')]) as commands:
                rows = image_runtime.recover_job(root)
            self.assertTrue(rows[0]['removed'])
            self.assertEqual(rows[1]['reason'], 'OWNER_MISMATCH')
            removals = [call.args[0] for call in commands.call_args_list if call.args[0][1:3] == ['rm', '-f']]
            self.assertEqual(removals, [['docker', 'rm', '-f', 'a' * 64]])

    def test_analysis_tools_only_missing_filter(self):
        with tempfile.TemporaryDirectory() as directory:
            runtime_dir = Path(directory) / 'runtime'
            probe = runtime_dir / '00-probe'
            probe.mkdir(parents=True)
            for error, expected in [
                ('MISSING_RUNTIME_TOOLS: git, strace', 'MISSING_RUNTIME_TOOLS: git, strace'),
                ('MISSING_RUNTIME_TOOLS: strace', 'MISSING_RUNTIME_TOOLS: strace'),
                ('MISSING_RUNTIME_TOOLS: gcc, git, strace', None),
                ('MISSING_RUNTIME_TOOLS: make', None),
                ('OTHER_ERROR', None),
            ]:
                (probe / 'result.json').write_text(json.dumps({'status': 'FAILED', 'error': error}), encoding='utf-8')
                self.assertEqual(pipeline._analysis_tools_only_missing(runtime_dir), expected)


if __name__ == '__main__':
    unittest.main()
