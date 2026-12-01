"""Independent transport expectations; native execution is also cloud-tested."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT/'labs/e13e14'), str(ROOT/'labs/e11e12')]
import runtime_http
import orchestrate
import service
from pipeline import Failure


class TransportTests(unittest.TestCase):
    def test_stage_failure_is_not_logged_as_successful_rpc(self):
        self.assertEqual(runtime_http.outcome({'status':'SUCCEEDED','data':{'status':'TIMED_OUT'}}),
                         ('TIMED_OUT','DRAFT_TIMED_OUT'))
        self.assertEqual(runtime_http.outcome({'status':'SUCCEEDED','data':{'accepted':False}}),
                         ('FAILED','REPAIR_REJECTED'))

    def test_native_roles_cover_detection_incremental_and_repair(self):
        cases = [('full', {}, 'buildchecker'), ('scan', {}, 'echecker'),
                 ('a-clib-collect', {'old': '/course/work/cache.json'}, 'echecker'),
                 ('a-clib-collect', {}, 'buildchecker'), ('clib-patch', {}, 'mdfixer'),
                 ('clib-validate', {}, 'mdfixer'), ('probe', {}, 'draft')]
        for op, data, expected in cases:
            self.assertEqual(runtime_http.role_for(op, data), expected)

    def test_unlisted_native_operation_rejected(self):
        with self.assertRaises(Failure):
            runtime_http.role_for('shell', {'command': 'true'})

    def test_wire_maps_host_paths_but_retains_relative_dependencies(self):
        got = runtime_http.wire({'project': ROOT/'work/job/target', 'dependency': 'src/version.h'})
        expected_project = '/course/work/job/target' if '\\' not in str(ROOT) else str(ROOT/'work/job/target')
        self.assertEqual(got, {'project': expected_project, 'dependency': 'src/version.h'})

    def test_input_path_escape_rejected(self):
        with self.assertRaises(ValueError):
            orchestrate.host_path('/course/data/../../etc/passwd')

    def test_failed_transport_saved_before_propagation(self):
        with tempfile.TemporaryDirectory() as tmp:
            dispatch = runtime_http.Dispatch(Path(tmp))
            (Path(tmp)/'identity.json').write_text(json.dumps({'job_id':'job-a','trace_id':'trace-a'}))
            with patch.object(runtime_http, 'request', side_effect=OSError('offline')):
                with self.assertRaises(OSError):
                    dispatch.call('draft', {'operation': 'draft'})
            records = json.loads((Path(tmp)/'http-records.json').read_text())
            self.assertEqual(records[0]['status'], 'FAILED')
            self.assertEqual(records[0]['role'], 'draft')

    def test_changed_runtime_image_refused_before_returning_data(self):
        class Fake:
            out = Path(tempfile.gettempdir()).resolve()
            def call(self, role, payload):
                return {'execution_image_id': 'sha256:'+'b'*64, 'data': {}}
        with self.assertRaises(Failure) as error:
            runtime_http.HTTPRuntime('sha256:'+'a'*64, Fake.out/'runtime', Fake())
        self.assertEqual(error.exception.code, 'IMAGE_MISMATCH')

    def test_other_job_http_response_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            out=Path(tmp)
            (out/'identity.json').write_text(json.dumps({'job_id':'job-a','trace_id':'trace-a'}))
            with patch.object(runtime_http,'request',return_value={
                    'status':'SUCCEEDED','job_id':'job-b','trace_id':'trace-a','data':{}}):
                with self.assertRaises(Failure) as error:
                    runtime_http.Dispatch(out).call('draft',{'operation':'draft'})
            self.assertEqual(error.exception.code,'SCHEMA_MISMATCH')

    def test_role_cannot_execute_another_capability(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(service, 'ROOT', Path(tmp).resolve()):
            job = Path(tmp).resolve()/'work/job';job.mkdir(parents=True)
            (job/'identity.json').write_text(json.dumps({'job_id':'job-a','trace_id':'trace-a'}))
            with patch.object(service, 'ROLE', 'echecker'):
                with self.assertRaises(Failure) as error:
                    service.run({'operation': 'patch', 'job_out': str(job), 'data': {},'job_id':'job-a','trace_id':'trace-a'})
            self.assertEqual(error.exception.code, 'WRONG_ROLE')

    def test_same_image_is_bound_to_successful_draft_before_native_start(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(service, 'ROOT', Path(tmp).resolve()):
            job = Path(tmp).resolve()/'work/job';job.mkdir(parents=True)
            (job/'identity.json').write_text(json.dumps({'job_id':'job-a','trace_id':'trace-a'}))
            (job/'draft.json').write_text(json.dumps({'status':'SUCCEEDED','execution_image_id':'sha256:'+'a'*64}))
            with patch.object(service, 'ROLE', 'draft'), patch.object(service, 'ImageRuntime') as runtime:
                with self.assertRaises(Failure) as error:
                    service.run({'operation':'probe','job_out':str(job),'image_id':'sha256:'+'b'*64,'runtime':str(job/'runtime'),'data':{},'job_id':'job-a','trace_id':'trace-a'})
                runtime.assert_not_called()
            self.assertEqual(error.exception.code, 'IMAGE_MISMATCH')


if __name__ == '__main__':
    unittest.main()
