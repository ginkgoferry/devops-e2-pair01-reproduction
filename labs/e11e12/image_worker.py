"""Run detection and validation inside the immutable DRAFT image."""
import argparse
import json
from pathlib import Path
import platform
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'labs/e11e12'), str(ROOT / 'labs/e8e10'),
               str(ROOT / 'labs/e11e12/environment/services/buildchecker')]
from lab import patch, scan, validate
from buildchecker.fullcheck import full_check


def execute(operation, data):
    if operation == 'probe':
        names = ['gcc', 'make', 'git', 'strace']
        missing = [name for name in names if not shutil.which(name)]
        if missing:
            raise ValueError('MISSING_RUNTIME_TOOLS: ' + ', '.join(missing))
        return {'python': platform.python_version(), 'machine': platform.machine(),
                'tools': {name: subprocess.check_output([name, '--version'], text=True).splitlines()[0]
                          for name in names}}
    project = Path(data['project'])
    if operation == 'a-clib-detect':
        from clib_a_adapter import detect
        return detect(project, data['out'], data['image_id'], data.get('old'))
    if operation.startswith('clib-'):
        import clib_consumer
        if operation=='clib-patch':
            diff,edits=clib_consumer.patch(project,data['report']);return {'diff':diff,'edits':edits}
        if operation=='clib-validate':return clib_consumer.validate(project,Path(data['patch']),Path(data['out']))
        if operation=='clib-full':return clib_consumer.full(project,Path(data['out']))
        raise ValueError('Unknown clib operation')
    if operation == 'full':
        result = full_check(project, Path(data['out']))
        if result['status'] != 'SUCCEEDED':
            raise ValueError('FULL_CHECK_FAILED: ' + str(result.get('error')))
        return result
    if operation == 'scan':
        old = json.loads(Path(data['old']).read_text()) if data.get('old') else None
        return scan(project, old)
    if operation == 'patch':
        report = json.loads(Path(data['report']).read_text())
        diff, edits = patch(project, report)
        return {'diff': diff, 'edits': edits}
    if operation == 'validate':
        return validate(project, Path(data['patch']), Path(data['out']), data.get('fail_test', False))
    raise ValueError('Unknown worker operation')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('operation', choices=['probe', 'full', 'scan', 'patch', 'validate', 'clib-patch', 'clib-validate', 'clib-full', 'a-clib-detect'])
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--result', type=Path, required=True)
    a = p.parse_args()
    try:
        result = {'status': 'SUCCEEDED', 'data': execute(a.operation, json.loads(a.input.read_text()))}
        code = 0
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        result = {'status': 'FAILED', 'error': str(error)}
        code = 1
    a.result.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n')
    return code


if __name__ == '__main__':
    raise SystemExit(main())
