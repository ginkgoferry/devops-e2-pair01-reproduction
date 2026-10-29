"""Record one explicitly requested E5 build OR verification; no repair loop."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import uuid

from lab_cloud import execute
from review_e5_candidates import digest, instructions

ROOT = Path(__file__).resolve().parents[1]


def fresh_output(value):
    output = (ROOT / value).resolve()
    if ROOT / 'work' not in output.parents or output.exists():
        raise ValueError('Use a new directory below e5/B-draft/work/')
    output.mkdir(parents=True)
    subprocess.run([sys.executable, str(ROOT / 'scripts/record_run.py'), '--out', str(output / 'source.json')], cwd=ROOT, check=True)
    return output


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    sub = ap.add_subparsers(dest='stage', required=True)
    build = sub.add_parser('build')
    build.add_argument('--candidate', required=True)
    build.add_argument('--project', required=True)
    build.add_argument('--out', required=True)
    build.add_argument('--timeout', type=int, default=1200)
    verify = sub.add_parser('verify')
    verify.add_argument('--build', required=True, help='Evidence directory from a successful manual build')
    verify.add_argument('--out', required=True)
    verify.add_argument('--timeout', type=int, default=30)
    args = ap.parse_args(argv)
    if sys.platform != 'linux':
        ap.error('Execute after SSH login on the Linux course server')
    if args.timeout <= 0:
        ap.error('--timeout must be positive')
    if args.stage == 'build':
        sid = subprocess.check_output(['git', 'config', '--local', 'user.name'], cwd=ROOT, text=True).strip()
        if not re.fullmatch(r'[0-9]{6,16}', sid):
            ap.error('Set local Git user.name to your student ID')
        candidate = (ROOT / args.candidate).resolve()
        project = (ROOT / args.project).resolve()
        if not candidate.is_file() or not project.is_dir():
            ap.error('Candidate and project must exist')
        if any(p.is_symlink() for p in project.rglob('*')):
            ap.error('Use a project snapshot without symlinks')
        if project == ROOT or ROOT in project.parents and ROOT / 'work' not in project.parents:
            ap.error('Use the copied project under work/, not the service source tree')
        planned = (ROOT / args.out).resolve()
        if planned == project or project in planned.parents:
            raise ValueError('Output must be outside the input project')
        output = fresh_output(args.out)
        shutil.copyfile(candidate, output / 'Dockerfile')
        shutil.copytree(project, output / 'project')
        hashes = {str(p.relative_to(output)): hashlib.sha256(p.read_bytes()).hexdigest()
                  for p in sorted(output.rglob('*')) if p.is_file() and p.name != 'source.json'}
        tag = f'course1027-e5-candidate:{sid}-{uuid.uuid4().hex[:8]}'
        result = {'stage': 'build', 'tag': tag, 'candidate_origin': str(candidate),
                  'project_origin': str(project), 'input_sha256': hashes,
                  'candidate_sha256': hashes['Dockerfile'],
                  'normalized_candidate_sha256': digest('\n'.join(instructions((output / 'Dockerfile').read_text())))}
        (output / 'inputs.json').write_text(json.dumps(result, indent=2))
        code = execute(['docker', 'build', '--progress=plain', '-f', str(output / 'Dockerfile'), '-t', tag,
                        str(output / 'project')], output / 'build', args.timeout)
        result['build_exit_code'] = code
        if code == 0:
            code = execute(['docker', 'image', 'inspect', tag, '--format', '{{.Id}}'], output / 'image', 30)
            if code == 0:
                image_id = (output / 'image/stdout.log').read_text().strip()
                if re.fullmatch(r'sha256:[0-9a-f]{64}', image_id):
                    result['image_id'] = image_id
                else:
                    code = 1
            result['image_inspect_exit_code'] = code
        result['passed'] = code == 0
    else:
        build_dir = (ROOT / args.build).resolve()
        build_result = json.loads((build_dir / 'result.json').read_text())
        image_id = build_result.get('image_id', '')
        if not build_result.get('passed') or not re.fullmatch(r'sha256:[0-9a-f]{64}', image_id):
            ap.error('Choose a successful build with an immutable image ID')
        output = fresh_output(args.out)
        command = ['docker', 'run', '--rm', '--network', 'none', '--cpus', '1', '--memory', '256m',
                   '--pids-limit', '64', '--cidfile', str(output / 'container-id.txt'), image_id]
        code = execute(command, output / 'verify', args.timeout)
        text = (output / 'verify/stdout.log').read_text()
        result = {'stage': 'verify', 'build_evidence': str(build_dir), 'build_result_sha256': hashlib.sha256((build_dir / 'result.json').read_bytes()).hexdigest(), 'image_id': image_id,
                  'program_exit_code': code, 'expected_stdout': 'hello E3',
                  'stdout_matches': text.strip() == 'hello E3',
                  'passed': code == 0 and text.strip() == 'hello E3'}
    (output / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    return 0 if result['passed'] else 1


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        raise SystemExit(str(exc))
