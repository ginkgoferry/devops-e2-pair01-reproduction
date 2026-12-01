"""Leader wiring: complete A graphs, original identities and repair rollback."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import clib_pipeline
import pipeline
import prepare_clib_integration

C0 = '29b81162e796c6efa45d2ad42db8b191a04f771f'
IMAGE = 'sha256:' + 'a' * 64


def report(commit=C0):
    return {'schema_version': 'e8e10-1', 'profile': 'clib-e3-posix', 'commit': commit,
            'configuration_id': 'clib-posix-default', 'execution_image_id': IMAGE,
            'key': {'image_id': IMAGE},
            'actual': {'clib-configure': ['src/common/clib-settings.c'], 'x.o': ['x.h']},
            'declared': {'clib-configure': [], 'x.o': []},
            'findings': [{'type': 'MISSING', 'target': 'clib-configure', 'dependency': 'src/common/clib-settings.c'},
                         {'type': 'MISSING', 'target': 'x.o', 'dependency': 'x.h'},
                         {'type': 'REDUNDANT', 'target': 'clib-configure', 'dependency': 'unused.c'}],
            'reused': [], 'refreshed': ['clib-configure', 'x.o']}


class LeaderAIntegrationTests(unittest.TestCase):
    def test_host_preparation_emits_container_paths_without_host_directory_leakage(self):
        with patch.object(prepare_clib_integration, 'ROOT', Path('/home/student/research')):
            self.assertEqual(prepare_clib_integration.container_path(Path('/home/student/research/data/c0/repo')),
                             '/course/data/c0/repo')
            with self.assertRaises(ValueError): prepare_clib_integration.container_path(Path('/other/repo'))

    def test_full_graph_comparison_rejects_difference_outside_repair_target(self):
        before = report()
        for field in ('actual', 'declared', 'findings'):
            other = copy.deepcopy(before)
            if field == 'findings':
                other[field] = [f for f in other[field] if f['target'] != 'x.o']
            else:
                other[field]['x.o'] = ['other.h']
            with self.subTest(field=field), self.assertRaises(pipeline.Failure) as ctx:
                clib_pipeline.compare_detection(before, other)
            self.assertEqual(ctx.exception.code, 'FINDINGS_MISMATCH')

    def test_a_source_and_b_runtime_image_are_both_bound(self):
        for field in ('commit', 'execution_image_id', 'cache_image'):
            value = report()
            if field == 'cache_image': value['key']['image_id'] = 'sha256:' + 'b' * 64
            else: value[field] = 'different'
            with self.subTest(field=field), self.assertRaises(pipeline.Failure) as ctx:
                clib_pipeline.check_detection(value, C0, IMAGE)
            self.assertEqual(ctx.exception.code, 'STALE_REPORT' if field == 'commit' else 'IMAGE_MISMATCH')

    def test_standalone_clib_a_requires_an_immutable_execution_image(self):
        for image in (None, 'latest', 'course:student'):
            with self.assertRaises(pipeline.Failure) as ctx:
                clib_pipeline.check_request({'mode': 'e11-a', 'base': C0, 'target': C0,
                                             'execution_image_id': image})
            self.assertEqual(ctx.exception.code, 'INVALID_IMAGE_ID')

    def run_pipeline(self, folder, fail_recheck=False, bad_target=False):
        repo = folder/'repo'; repo.mkdir(); (repo/'Makefile').write_text('original\n')
        broken = folder/'broken'; broken.write_text('FROM python:3.13-slim\n')
        request = {'mode': 'e12', 'profile': 'clib-e3-posix', 'repo': str(repo),
                   'base': C0, 'target': C0, 'candidate': str(folder/'candidate'),
                   'broken_dockerfile': str(broken)}
        def snapshot(repo, revision, dest, logs):
            dest.mkdir(); (dest/'Makefile').write_text('original\n')
            (dest/'.git').mkdir(); (dest/'.git/HEAD').write_text(C0+'\n')
            return revision
        def build(project, candidate, out, expected, timeout):
            result = {'status': 'SUCCEEDED', 'attempts': [{'image_id': IMAGE}]}
            pipeline.save(out/'result.json', result)
            return result
        operations = []
        def operation(name, data):
            operations.append(name)
            if name == 'a-clib-collect':
                out = Path(data['out']); value = report()
                if bad_target and out.name == 'incremental-a': value['commit'] = 'b'*40
                if out.name == 'final-full' and not fail_recheck:
                    value['findings'] = [f for f in value['findings'] if not (
                        f['type'] == 'MISSING' and f['target'] == 'clib-configure')]
                pipeline.save(out/'all-target-report.json', value)
                pipeline.save(out/'full/actual-graph.json', [])
                pipeline.save(out/'full/findings.json', {'findings': value['findings']})
                return value
            if name == 'clib-patch': return {'diff': 'a candidate patch', 'edits': [{'style': 'macro'}]}
            if name == 'clib-validate':
                (Path(data['project'])/'Makefile').write_text('patched\n')
                verdict = {'accepted': True}
                pipeline.save(Path(data['out'])/'validation.json', verdict)
                return verdict
            raise AssertionError('Unexpected operation: '+name)
        with patch.object(clib_pipeline, 'snapshot', side_effect=snapshot), \
             patch('draft_adapter.build', side_effect=build), \
             patch('image_runtime.ImageRuntime') as runtime, \
             patch('consumer.run', return_value=C0):
            runtime.return_value.image_id = IMAGE
            runtime.return_value.toolchain = {'tools': {}}
            runtime.return_value.run.side_effect = operation
            result = pipeline.execute(request, folder/'out')
        self.assertEqual((repo/'Makefile').read_text(), 'original\n')
        return result, operations

    def test_five_stages_bind_actual_a_report_and_keep_unrepaired_targets_visible(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); result, operations = self.run_pipeline(root)
            self.assertEqual(result['status'], 'SUCCEEDED', result)
            self.assertEqual([x['name'] for x in result['stages']],
                             ['draft', 'full-check', 'incremental-check', 'repair', 'recheck'])
            self.assertEqual(operations.count('a-clib-collect'), 4)
            self.assertNotIn('clib-full', operations)
            repair = json.loads((root/'out/repair.json').read_text())
            upstream = next(x['artifact'] for x in result['stages'] if x['name'] == 'incremental-check')
            self.assertEqual(repair['data']['input_report'], upstream)
            final = json.loads((root/'out/recheck.json').read_text())
            self.assertEqual(final['data']['other_target_missing'], 1)
            self.assertEqual(final['data']['findings'],
                             [{'type': 'REDUNDANT', 'target': 'clib-configure', 'dependency': 'unused.c'}])
            for stage in result['stages']:
                envelope = json.loads((root/'out'/(stage['name']+'.json')).read_text())
                self.assertEqual((envelope['job_id'], envelope['trace_id'], envelope['execution_image_id']),
                                 (result['job_id'], result['trace_id'], IMAGE))

    def test_final_a_recheck_failure_restores_the_working_copy(self):
        with tempfile.TemporaryDirectory() as name:
            root = Path(name); result, _ = self.run_pipeline(root, fail_recheck=True)
            self.assertEqual(result['error']['code'], 'RECHECK_FAILED', result)
            self.assertEqual((root/'out/target-project/Makefile').read_text(), 'original\n')
            self.assertNotIn('recheck', [x['name'] for x in result['stages']])

    def test_stale_a_current_report_stops_before_repair(self):
        with tempfile.TemporaryDirectory() as name:
            result, operations = self.run_pipeline(Path(name), bad_target=True)
            self.assertEqual(result['error']['code'], 'STALE_REPORT', result)
            self.assertNotIn('clib-patch', operations)


if __name__ == '__main__': unittest.main()
