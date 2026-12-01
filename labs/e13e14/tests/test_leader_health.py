"""A long role operation must not block readiness or race another operation."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'labs/e13e14'))
import service


class RoleHealthTests(unittest.TestCase):
    def test_health_remains_available_during_a_long_operation(self):
        entered = threading.Event()
        release = threading.Event()
        errors = []
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            job = root / 'work/job'
            job.mkdir(parents=True)
            (job / 'identity.json').write_text(json.dumps(dict(job_id='job-health', trace_id='trace-health')))

            def long_operation(*args):
                entered.set()
                if not release.wait(4):
                    raise OSError('Test release deadline exceeded')
                return dict(status='SUCCEEDED', data={})

            def post():
                try:
                    req = Request(url + '/v1/run', data=json.dumps(dict(job_out=str(job))).encode(),
                                  headers={'Content-Type': 'application/json'})
                    with urlopen(req, timeout=6) as response:
                        self.assertEqual(response.status, 200)
                except Exception as error:
                    errors.append(error)

            with patch.object(service, 'ROOT', root), patch.object(service, 'ROLE', 'draft'), \
                    patch.object(service, 'run', side_effect=long_operation), \
                    patch.object(service.Handler, 'log_message'), contextlib.redirect_stdout(io.StringIO()):
                factory = getattr(service, 'create_server',
                                  lambda host, port: service.HTTPServer((host, port), service.Handler))
                server = factory('127.0.0.1', 0)
                url = 'http://127.0.0.1:' + str(server.server_port)
                thread = threading.Thread(target=server.serve_forever, daemon=True)
                thread.start()
                worker = threading.Thread(target=post)
                worker.start()
                try:
                    self.assertTrue(entered.wait(2))
                    with urlopen(url + '/health', timeout=0.5) as response:
                        self.assertEqual(json.load(response), dict(status='ok', role='draft'))
                    self.assertFalse(release.is_set())
                finally:
                    release.set()
                    worker.join(6)
                    server.shutdown()
                    server.server_close()
                    thread.join(2)
                self.assertFalse(errors, errors)


if __name__ == '__main__':
    unittest.main()
