import json
import pathlib
import subprocess
import sys

root = pathlib.Path(__file__).parent
out = root / (sys.argv[1] if len(sys.argv) > 1 else 'review-evidence')
out.mkdir(exist_ok=False)
results = []

def run(label, argv, timeout=900):
    print('RUN', label, flush=True)
    try:
        with (out / (label + '.log')).open('w') as stream:
            p = subprocess.run(argv, cwd=root, text=True, stdout=stream,
                               stderr=subprocess.STDOUT, timeout=timeout)
        code, output = p.returncode, (out / (label + '.log')).read_text()
    except subprocess.TimeoutExpired as e:
        code, output = None, str(e)
    (out / (label + '.log')).write_text(output + '\nEXIT_CODE=' + str(code) + '\n')
    results.append(dict(label=label, argv=argv, exit_code=code))
    print('EXIT', label, code, flush=True)
    return code, output

run('docker-info', ['docker', 'info'])
broken = 'e3-draft-review-broken:9fqqhq'
good = 'e3-draft-review-reference:9fqqhq'
bcode, blog = run('broken-build', ['docker', 'build', '--platform', 'linux/amd64',
    '--progress=plain', '-f', 'e3/draft/Dockerfile.broken', '-t', broken, '.'])
gcode, glog = run('reference-build', ['docker', 'build', '--platform', 'linux/amd64',
    '--progress=plain', '-f', 'e3/draft/Dockerfile.reference', '-t', good, '.'])
checks = {'broken_missing_make': bcode not in (None, 0) and 'make: not found' in blog,
          'reference_build': gcode == 0}
if gcode == 0:
    icode, _ = run('image-inspect', ['docker', 'image', 'inspect', good])
    rcode, output = run('container-run', ['docker', 'run', '--rm', '--platform', 'linux/amd64', good], 120)
    checks['version_output'] = rcode == 0 and output.strip() == '2.8.5'
    tcode, _ = run('container-tools', ['docker', 'run', '--rm', '--platform', 'linux/amd64',
        good, 'sh', '-c', 'uname -m; cat /etc/os-release; gcc --version; make --version; git rev-parse HEAD; test -x ./clib'], 120)
    checks['tools_and_executable'] = tcode == 0 and icode == 0
summary = dict(member_commit='b37b292896abea728f2f4a096e6bd4683f20e77f',
    platform='linux/amd64', commands=results, checks=checks, passed=all(checks.values()))
(out / 'summary.json').write_text(json.dumps(summary, indent=2))
print(json.dumps(checks), flush=True)
print('EVIDENCE_DIR=' + str(out), flush=True)
sys.exit(0 if summary['passed'] else 1)
