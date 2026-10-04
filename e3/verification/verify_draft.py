#!/usr/bin/env python3
"""Independently replay the DRAFT reference baseline, not the automatic tool."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import shutil
import sys
import tempfile

from verify import ROOT, REPO, Recorder, environment, sha256, write_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--platform', default='linux/amd64')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    output = args.output or ROOT / 'evidence' / ('draft-' + stamp)
    output.mkdir(parents=True, exist_ok=False)
    recorder = Recorder(output)
    source = REPO / 'e3' / 'draft'
    files = ['Dockerfile.broken', 'Dockerfile.reference', 'PINNED.json', 'ORACLE.json']
    write_json(output / 'input-hashes.json', {
        **{'e3/draft/' + name: sha256(source / name) for name in files},
        'e3/verification/verify_draft.py': sha256(Path(__file__)),
        'e3/verification/verify.py': sha256(ROOT / 'verify.py')})
    environment(output)
    oracle = json.loads((source / 'ORACLE.json').read_text())
    write_json(output / 'oracle.json', oracle)
    error = None
    try:
        recorder.run('docker-engine', ['docker', 'info'], REPO)
        with tempfile.TemporaryDirectory(prefix='e3-draft-final-') as temp:
            work = Path(temp)
            recorder.path_labels[str(work)] = '<isolated-build-context>'
            copied = work / 'e3' / 'draft'
            copied.mkdir(parents=True)
            for name in files:
                shutil.copy2(source / name, copied / name)
            tag = 'e3-b-group-reference:' + stamp.lower()
            broken = recorder.run('broken-build', [
                'docker', 'build', '--platform', args.platform, '--progress=plain',
                '-f', 'e3/draft/Dockerfile.broken', '.'], work,
                expected_exit='nonzero', timeout=900)
            recorder.check('broken-is-missing-make',
                oracle['expected_broken_failure']['must_contain'] in
                broken['stdout'] + broken['stderr'])
            recorder.run('reference-build', [
                'docker', 'build', '--platform', args.platform, '--progress=plain',
                '-f', 'e3/draft/Dockerfile.reference', '-t', tag, '.'], work, timeout=900)
            image = recorder.run('image-inspect', ['docker', 'image', 'inspect', tag], work)
            write_json(output / 'image.json', json.loads(image['stdout']))
            recorder.run('container-tools', ['docker', 'run', '--rm', '--platform',
                args.platform, tag, 'sh', '-c',
                'uname -m; cat /etc/os-release; gcc --version; make --version'], work)
            recorder.run('container-source-and-executable', ['docker', 'run', '--rm',
                '--platform', args.platform, tag, 'sh', '-c',
                'test -x ./clib && git rev-parse HEAD'], work,
                expected_stdout=oracle['repository']['commit'] + '\n')
            recorder.run('container-functional', ['docker', 'run', '--rm',
                '--platform', args.platform, tag], work,
                expected_exit=oracle['expected_exit_code'],
                expected_stdout=oracle['expected_stdout'] + '\n')
    except Exception as exc:
        error = str(exc)
    write_json(output / 'summary.json', {
        'mode': 'draft-independent-baseline', 'status': 'FAILED' if error else 'PASSED',
        'error': error, 'platform': args.platform, 'checks': recorder.checks,
        'scope': 'Fixed Dockerfiles and clib C0; Windows run.ps1 and automatic DRAFT not executed.'})
    print('EVIDENCE_DIR=' + str(output))
    if error:
        print(error, file=sys.stderr)
    return 1 if error else 0


if __name__ == '__main__':
    sys.exit(main())
