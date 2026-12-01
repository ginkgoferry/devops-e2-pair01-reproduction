"""Dispatch native operations through four roles, keeping the maintained pipeline."""
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'labs/e11e12'))
from image_runtime import ImageRuntime, immutable_image
from pipeline import Failure, save


def wire(value):
    if isinstance(value, Path):
        value = str(value)
    if isinstance(value, str) and value.startswith(str(ROOT)+'/'):
        return '/course/'+Path(value).relative_to(ROOT).as_posix()
    if isinstance(value, dict):
        return {k: wire(v) for k, v in value.items()}
    if isinstance(value, (tuple, list)):
        return [wire(v) for v in value]
    return value


def role_for(operation, data):
    if operation == 'probe':
        return 'draft'
    if operation in ('full', 'clib-full'):
        return 'buildchecker'
    if operation == 'scan':
        return 'echecker'
    if operation == 'a-clib-collect':
        return 'echecker' if data.get('old') else 'buildchecker'
    if operation in ('patch', 'validate', 'clib-patch', 'clib-validate'):
        return 'mdfixer'
    raise Failure('UNSUPPORTED_OPERATION', operation)


def request(url, payload):
    req = Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urlopen(req, timeout=900) as response:
            result = json.load(response)
    except HTTPError as error:
        result = json.loads(error.read())
        raise Failure(result.get('error_code', 'SERVICE_FAILED'), result.get('error', str(error))) from error
    if result.get('status') != 'SUCCEEDED':
        raise Failure('SERVICE_FAILED', 'Role did not return SUCCEEDED')
    return result


def outcome(result):
    """A completed RPC can carry a rejected build or patch verdict."""
    payload = result.get('data', {})
    if isinstance(payload, dict):
        if payload.get('status') in ('FAILED', 'TIMED_OUT'):
            return payload['status'], 'DRAFT_'+payload['status']
        if payload.get('accepted') is False:
            return 'FAILED', 'REPAIR_REJECTED'
    return result['status'], result.get('error_code')


class Dispatch:
    def __init__(self, out):
        self.out = Path(out).resolve()
        base = int(os.environ.get('E14_PORT_BASE', '28080'))
        self.urls = {role: 'http://127.0.0.1:'+str(base+i)
                     for i, role in enumerate(('buildchecker', 'echecker', 'draft', 'mdfixer'), 1)}
        self.records = []

    def call(self, role, payload):
        identity = json.loads((self.out/'identity.json').read_text())
        payload = dict(payload, **identity)
        started = time.monotonic()
        record = {'role': role, 'operation': payload.get('operation'), 'url': self.urls[role],
                  'request': wire(payload), 'status': 'RUNNING'}
        try:
            result = request(self.urls[role]+'/v1/run', wire(payload))
            if any(result.get(k) != identity[k] for k in ('job_id', 'trace_id')):
                raise Failure('SCHEMA_MISMATCH', 'HTTP role response belongs to another job/trace')
            status, error_code = outcome(result)
            record.update(status=status, rpc_status='SUCCEEDED', error_code=error_code, response=result)
            return result
        except (ValueError, OSError) as error:
            record.update(status='FAILED', error_code=getattr(error, 'code', type(error).__name__), error=str(error))
            raise
        finally:
            record['elapsed_ms'] = round((time.monotonic()-started)*1000)
            self.records.append(record)
            save(self.out/'http-records.json', self.records)

    def draft(self, project, candidate, out, expected_output, timeout):
        response = self.call('draft', {'operation': 'draft', 'project': str(project),
            'candidate': str(candidate), 'out': str(out), 'expected_output': expected_output,
            'build_timeout': timeout, 'job_out': str(self.out)})
        return response['data']

    def runtime(self, image_id, evidence):
        return HTTPRuntime(image_id, evidence, self)


class HTTPRuntime(ImageRuntime):
    def __init__(self, image_id, evidence, dispatch):
        self.image_id = immutable_image(image_id)
        self.evidence = Path(evidence).resolve()
        self.dispatch = dispatch
        self.records = []
        if not self.evidence.is_relative_to(dispatch.out):
            raise Failure('UNSAFE_RUNTIME_PATH', 'Runtime must belong to this job')
        self.toolchain = self.run('probe', {})

    def run(self, operation, data):
        role = role_for(operation, data)
        result = self.dispatch.call(role, {'operation': operation, 'data': data,
            'image_id': self.image_id, 'runtime': str(self.evidence), 'job_out': str(self.dispatch.out)})
        if result.get('execution_image_id') != self.image_id:
            raise Failure('IMAGE_MISMATCH', 'Role returned another runtime image')
        self.records.append({'role': role, 'operation': operation})
        return result['data']
