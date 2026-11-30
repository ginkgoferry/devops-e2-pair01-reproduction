"""Execute each downstream phase in DRAFT's inspected image, with evidence."""
import json
import os
from pathlib import Path
import re
import subprocess
from pipeline import ROOT, Failure, save


def immutable_image(value):
    if not isinstance(value, str) or not re.fullmatch(r'sha256:[0-9a-f]{64}', value):
        raise Failure('INVALID_IMAGE_ID', 'Use DRAFT image_id, not a mutable tag')
    return value


def host_root():
    value = os.environ.get('E11E12_HOST_ROOT')
    if value:
        path = Path(value)
        if path.is_absolute() and ',' not in value:
            return path
        raise Failure('HOST_ROOT_REQUIRED', 'Host checkout path must be absolute')
    # Also support existing callers that mount /course without the explicit variable.
    cid = os.environ.get('HOSTNAME', '')
    if re.fullmatch(r'[0-9a-f]{12,64}', cid):
        inspected = json.loads(subprocess.check_output(['docker', 'inspect', cid]))[0]
        matches = [m['Source'] for m in inspected['Mounts']
                   if m['Type'] == 'bind' and m['Destination'] == str(ROOT)]
        if len(matches) == 1:
            return Path(matches[0])
    raise Failure('HOST_ROOT_REQUIRED', 'Start through run_e11e12.py on the Linux host')


def recover_job(evidence):
    """Reclaim only recorded containers whose owner label matches this job."""
    evidence = Path(evidence)
    records = []
    runtime = evidence / 'runtime'
    for path in sorted(runtime.glob('*/container.json')):
        cid = json.loads(path.read_text()).get('Id')
        if not isinstance(cid, str) or not re.fullmatch(r'[0-9a-f]{64}', cid):
            continue
        inspected = subprocess.run(['docker', 'inspect', cid], capture_output=True, text=True, timeout=30)
        if inspected.returncode:
            records.append({'container_id': cid, 'already_absent': True})
            continue
        info = json.loads(inspected.stdout)[0]
        if (info['Config'].get('Labels') or {}).get('e11e12.owner') != str(runtime):
            records.append({'container_id': cid, 'removed': False, 'reason': 'OWNER_MISMATCH'})
            continue
        removed = subprocess.run(['docker', 'rm', '-f', cid], capture_output=True, text=True, timeout=30)
        records.append({'container_id': cid, 'removed': removed.returncode == 0})
    if runtime.exists():
        save(evidence / 'runtime-recovery.json', {'reason': 'SERVER_RESTARTED', 'containers': records})
    return records


class ImageRuntime:
    def __init__(self, image_id, evidence):
        self.image_id = immutable_image(image_id)
        self.evidence = Path(evidence).resolve()
        if not self.evidence.is_relative_to((ROOT / 'work').resolve()):
            raise Failure('UNSAFE_RUNTIME_PATH', 'Runtime evidence must be under work/')
        self.host = host_root()
        self.evidence.mkdir(parents=True, exist_ok=False)
        self.records = []
        self.toolchain = self.run('probe', {})
        save(self.evidence / 'toolchain.json', self.toolchain)

    def run(self, operation, data):
        folder = self.evidence / f'{len(self.records):02d}-{operation}'
        folder.mkdir()
        save(folder / 'input.json', data)
        result_file = folder / 'result.json'
        command = ['docker', 'create', '--network', 'none', '--read-only',
                   '--label', 'e11e12.owner=' + str(self.evidence),
                   '--cpus', '1', '--memory', '512m', '--pids-limit', '256',
                   '--cap-add', 'SYS_PTRACE', '--security-opt', 'no-new-privileges',
                   '--user', f'{os.getuid()}:{os.getgid()}', '--tmpfs', '/tmp:rw,nosuid,size=64m',
                   '-e', 'HOME=/tmp', '-e', 'PYTHONDONTWRITEBYTECODE=1',
                   '-e', 'A_EXECUTION_IMAGE_ID=' + self.image_id,
                   '--mount', f'type=bind,src={self.host},dst={ROOT},readonly',
                   '--mount', f'type=bind,src={self.host / "work"},dst={ROOT / "work"}',
                   '-w', str(ROOT), '--entrypoint', 'python3', self.image_id,
                   'labs/e11e12/image_worker.py', operation,
                   '--input', str(folder / 'input.json'), '--result', str(result_file)]
        save(folder / 'command.json', command)
        record = {'operation': operation, 'requested_image_id': self.image_id,
                  'evidence': str(folder.relative_to(ROOT)), 'exit_code': None}
        cid = None
        try:
            created = subprocess.run(command, text=True, capture_output=True, timeout=30)
            (folder / 'create-stderr.log').write_text(created.stderr)
            cid = created.stdout.strip()
            if created.returncode or not re.fullmatch(r'[0-9a-f]{64}', cid):
                cid = None
                raise Failure('RUNTIME_CREATE_FAILED', created.stderr)
            info = json.loads(subprocess.check_output(['docker', 'inspect', cid]))[0]
            record.update(container_id=cid, actual_image_id=info['Image'],
                          network_mode=info['HostConfig']['NetworkMode'])
            save(folder / 'container.json', {'Id': cid, 'Image': info['Image'],
                 'User': info['Config']['User'], 'NetworkMode': info['HostConfig']['NetworkMode'],
                 'ReadonlyRootfs': info['HostConfig']['ReadonlyRootfs']})
            if info['Image'] != self.image_id:
                raise Failure('IMAGE_MISMATCH', 'Container did not use the selected DRAFT image')
            with (folder / 'stdout.log').open('w') as stdout, (folder / 'stderr.log').open('w') as stderr:
                subprocess.run(['docker', 'start', '-a', cid], stdout=stdout, stderr=stderr, timeout=300)
            state = json.loads(subprocess.check_output(['docker', 'inspect', cid]))[0]['State']
            save(folder / 'state.json', state)
            record['exit_code'] = state['ExitCode']
            if state['ExitCode'] or not result_file.is_file():
                raise Failure('RUNTIME_FAILED', f'{operation} failed; inspect {folder.name}')
            result = json.loads(result_file.read_text())
            if result['status'] != 'SUCCEEDED':
                raise Failure('RUNTIME_FAILED', result.get('error', operation))
            return result['data']
        except subprocess.TimeoutExpired:
            record.update(exit_code=124, timed_out=True)
            raise
        finally:
            if cid:
                try:
                    cleanup = subprocess.run(['docker', 'rm', '-f', cid], capture_output=True, text=True, timeout=30)
                    (folder / 'cleanup.log').write_text(cleanup.stdout + cleanup.stderr)
                    record['removed'] = cleanup.returncode == 0
                except (OSError, subprocess.TimeoutExpired) as error:
                    record.update(removed=False, cleanup_error=type(error).__name__)
            self.records.append(record)
            save(self.evidence / 'executions.json', {'image_id': self.image_id, 'executions': self.records})

    def full(self, project, out):
        return self.run('full', {'project': str(project), 'out': str(out)})

    def scan(self, project, old=None):
        data = {'project': str(project)}
        if old is not None:
            path = self.evidence / f'old-{len(self.records)}.json'
            save(path, old)
            data['old'] = str(path)
        return self.run('scan', data)

    def patch(self, project, report):
        path = self.evidence / f'report-{len(self.records)}.json'
        save(path, report)
        result = self.run('patch', {'project': str(project), 'report': str(path)})
        return result['diff'], result['edits']

    def validate(self, project, patchfile, out, fail_test=False):
        return self.run('validate', {'project': str(project), 'patch': str(patchfile),
                                   'out': str(out), 'fail_test': fail_test})
