"""Role endpoints; only DRAFT may launch offline native workers."""
import json
import os
from pathlib import Path
import sys
import time
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'labs/e11e12'), str(ROOT/'labs/e13e14')]
from image_runtime import ImageRuntime, immutable_image
from pipeline import Failure
from runtime_http import request, role_for, outcome

ROLE = os.environ.get('E14_ROLE', '')
RUNTIMES = {}


def local(value, area='work'):
    if not isinstance(value, str):
        raise Failure('INVALID_REQUEST', 'Expected path string')
    p = Path(value).resolve()
    allowed = ROOT/area
    if p == allowed or not p.is_relative_to(allowed):
        raise Failure('UNSAFE_RUNTIME_PATH', 'Path must be below '+str(allowed))
    return p


def run(data, executor=False):
    operation = data['operation']
    job = local(data['job_out'])
    if not (job/'identity.json').is_file():
        raise Failure('INVALID_REQUEST', 'Prepared pipeline job required')
    identity = json.loads((job/'identity.json').read_text())
    if any(not isinstance(identity.get(k), str) or not identity[k] or data.get(k) != identity[k]
           for k in ('job_id', 'trace_id')):
        raise Failure('SCHEMA_MISMATCH', 'HTTP request job/trace differs from durable input')
    if operation == 'draft':
        if ROLE != 'draft' or executor:
            raise Failure('WRONG_ROLE', 'Only DRAFT builds candidate images')
        project, out = local(data['project']), local(data['out'])
        if not project.is_relative_to(job) or not out.is_relative_to(job):
            raise Failure('UNSAFE_RUNTIME_PATH', 'DRAFT paths must belong to this job')
        candidate = local(data['candidate'], 'data')
        from draft_adapter import build
        result = build(project, candidate, out, data['expected_output'], data['build_timeout'])
        return {'status': 'SUCCEEDED', 'data': result}
    expected_role = role_for(operation, data.get('data', {}))
    if (executor and ROLE != 'draft') or (not executor and expected_role != ROLE):
        raise Failure('WRONG_ROLE', 'Operation sent to incorrect role')
    image = immutable_image(data['image_id'])
    draft = json.loads((job/'draft.json').read_text())
    if draft.get('execution_image_id') != image or draft.get('status') != 'SUCCEEDED':
        raise Failure('IMAGE_MISMATCH', 'Executor must use this job DRAFT result')
    evidence = local(data['runtime'])
    if not evidence.is_relative_to(job):
        raise Failure('UNSAFE_RUNTIME_PATH', 'Runtime belongs to another job')
    for field in ('project', 'out', 'old', 'patch'):
        if field in data.get('data', {}):
            if not local(data['data'][field]).is_relative_to(job):
                raise Failure('UNSAFE_RUNTIME_PATH', 'Native input belongs to another job')
    report = data.get('data', {}).get('report')
    if isinstance(report, str) and not local(report).is_relative_to(job):
        raise Failure('UNSAFE_RUNTIME_PATH', 'Report belongs to another job')
    if ROLE != 'draft':
        return request(os.environ.get('E14_EXECUTOR_URL', 'http://draft:8080')+'/v1/execute', data)
    key = str(evidence)
    if key not in RUNTIMES:
        RUNTIMES[key] = ImageRuntime(image, evidence)
        result = RUNTIMES[key].toolchain if operation == 'probe' else RUNTIMES[key].run(operation, data['data'])
    else:
        runtime = RUNTIMES[key]
        if runtime.image_id != image:
            raise Failure('IMAGE_MISMATCH', 'Runtime image cannot change within a job')
        result = runtime.run(operation, data['data'])
    return {'status': 'SUCCEEDED', 'data': result, 'execution_image_id': image}


class Handler(BaseHTTPRequestHandler):
    def reply(self, code, obj):
        raw = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        self.reply(200 if self.path == '/health' else 404,
                   {'status': 'ok', 'role': ROLE} if self.path == '/health' else {'error': 'NOT_FOUND'})

    def do_POST(self):
        # Keep native operations serial while health requests use another thread.
        with self.server.operation_lock:
            self.run_post()

    def run_post(self):
        if self.path not in ('/v1/run', '/v1/execute'):
            return self.reply(404, {'error': 'NOT_FOUND'})
        started = time.monotonic()
        data = {}
        result = {'status': 'FAILED'}
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 1024*1024:
                raise Failure('INVALID_REQUEST', 'Invalid body length')
            data = json.loads(self.rfile.read(size))
            if not isinstance(data, dict):
                raise Failure('INVALID_REQUEST', 'Object required')
            result = run(data, self.path == '/v1/execute')
            result.update(json.loads((local(data['job_out'])/'identity.json').read_text()))
            self.reply(200, result)
        except (ValueError, KeyError, TypeError, OSError) as error:
            result = {'status': 'FAILED', 'error_code': getattr(error, 'code', type(error).__name__), 'error': str(error)}
            self.reply(422, result)
        finally:
            ids = {}
            try:
                ids = json.loads((local(data['job_out'])/'identity.json').read_text())
            except (KeyError, TypeError, ValueError, OSError):
                pass
            status, error_code = outcome(result)
            print(json.dumps({'role': ROLE, 'stage': data.get('operation') if isinstance(data, dict) else None,
                **ids, 'status': status, 'rpc_status': result['status'],
                'elapsed_ms': round((time.monotonic()-started)*1000), 'error_code': error_code}), flush=True)


class RoleServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, handler):
        self.operation_lock = threading.Lock()
        super().__init__(address, handler)


def create_server(host='0.0.0.0', port=8080):
    return RoleServer((host, port), Handler)


if __name__ == '__main__':
    if ROLE not in ('draft', 'buildchecker', 'echecker', 'mdfixer'):
        raise SystemExit('Invalid E14_ROLE')
    create_server().serve_forever()
