"""Temporarily stop this checkout's EChecker, then prove full recovery."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import threading
import time
from urllib.request import urlopen

from leader_checks import no_leftovers, verify_run
from orchestrate import ROOT, execute, host_path
from pipeline import save


def execute_fault(request_file, out, project):
    out = Path(out).resolve()
    if out.exists() or not out.is_relative_to(ROOT / 'work') or out == ROOT / 'work':
        raise ValueError('Use a fresh work subdirectory')
    if not re.fullmatch(r'e14-[A-Za-z0-9][A-Za-z0-9_-]{0,60}', project):
        raise ValueError('Use the explicit isolated e14 Compose project')
    out.mkdir(parents=True)
    env = dict(os.environ, E14_ROOT=str(ROOT))
    compose = ['docker', 'compose', '-f', 'labs/e13e14/compose.yaml', '-p', project]
    request = json.loads(Path(request_file).read_text())
    repo = Path(host_path(request['repo']))
    head = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip()
    files = subprocess.check_output(['git', 'ls-files', '-z'], cwd=repo).decode().split('\0')
    before = {n: hashlib.sha256((repo/n).read_bytes()).hexdigest() for n in files if n}
    base = int(os.environ.get('E14_PORT_BASE', '28080'))
    roles = ['buildchecker', 'echecker', 'draft', 'mdfixer']

    def containers():
        ids = subprocess.check_output(compose + ['ps', '-a', '-q'], cwd=ROOT, env=env, text=True).split()
        values = json.loads(subprocess.check_output(['docker', 'inspect', *ids], text=True))
        result = {}
        for value in values:
            role = value['Config']['Labels']['com.docker.compose.service']
            assert value['Config']['Labels']['com.docker.compose.project'] == project
            assert any(m['Destination'] == '/course' and Path(m['Source']).resolve() == ROOT
                       for m in value['Mounts']), 'Do not touch another checkout'
            result[role] = {'id': value['Id'], 'state': value['State']['Status'],
                            'health': value['State'].get('Health', {}).get('Status')}
        assert set(result) == set(roles)
        return result

    def health():
        result = {}
        for i, role in enumerate(roles, 1):
            try:
                with urlopen(f'http://127.0.0.1:{base+i}/health', timeout=1) as response:
                    body = json.load(response)
                    result[role] = response.status == 200 and body == {'status':'ok', 'role':role}
            except OSError:
                result[role] = False
        return result

    def command(label, args):
        with (out/(label+'.log')).open('w') as log:
            subprocess.run(compose + args, cwd=ROOT, env=env, stdout=log,
                           stderr=subprocess.STDOUT, check=True)

    states = {'before': containers()}
    assert all(health().values())
    started = time.time()
    try:
        command('stop-echecker', ['stop', 'echecker'])
        states['during'] = containers()
        assert states['during']['echecker']['state'] == 'exited'
        failed = execute(request, out/'unavailable')
        assert failed['status'] == 'FAILED'
        calls = json.loads((out/'unavailable/http-records.json').read_text())
        assert calls[-1]['role'] == 'echecker' and calls[-1]['status'] == 'FAILED'
        no_leftovers(out/'unavailable')
    finally:
        command('restore-echecker', ['start', 'echecker'])
        for _ in range(60):
            if all(health().values()):
                break
            time.sleep(0.5)
        else:
            raise AssertionError('EChecker readiness did not recover')
        states['restored'] = containers()
        save(out/'service-states.json', states)
    for role in roles:
        assert states['before'][role]['id'] == states['restored'][role]['id']
        if role != 'echecker':
            assert states['during'][role]['state'] == 'running'
    samples = []
    stop = threading.Event()

    def observe():
        while not stop.wait(0.25):
            samples.append({'epoch':time.time(), 'health':health()})

    thread = threading.Thread(target=observe, daemon=True)
    thread.start()
    try:
        recovered = execute(request, out/'recovered')
    finally:
        stop.set()
        thread.join(8)
        save(out/'health-during-long-run.json', samples)
    check = verify_run(out/'recovered')
    no_leftovers(out/'recovered')
    assert samples and all(all(row['health'].values()) for row in samples)
    assert (failed['job_id'] != recovered['job_id'] and failed['trace_id'] != recovered['trace_id'])
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=repo, text=True).strip() == head
    assert before == {n: hashlib.sha256((repo/n).read_bytes()).hexdigest() for n in files if n}
    result = {'status':'TECHNICAL_FAULT_RECOVERY_PASS_NOT_E13_EXIT', 'compose_project':project,
              'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
              'failed_job':failed['job_id'], 'failed_trace':failed['trace_id'],
              'failure':failed.get('error'), 'recovery':check, 'health_samples':len(samples),
              'all_roles_ready_during_recovery':True, 'original_head':head,
              'original_tracked_files_unchanged':len(before), 'started_epoch':started,
              'finished_epoch':time.time(), 'partner_signoff':False, 'teacher_hidden_tests':'PENDING'}
    save(out/'summary.json', result)
    print(json.dumps(result), flush=True)
    return result


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--project', required=True)
    args = parser.parse_args()
    execute_fault(args.request, args.out, args.project)
