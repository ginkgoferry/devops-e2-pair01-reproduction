"""Public B-track integration of the pinned clib project, preserving upstream Git."""
import hashlib
import json
from pathlib import Path
import re
import shutil
from pipeline import ROOT, Failure, save

PROFILE = 'clib-e3-posix'
A_DETECTOR = ROOT / 'labs/e11e12/a_clib.py'


def check_request(request):
    mode = request['mode']
    if request.get('configuration_id', 'clib-posix-default') != 'clib-posix-default':
        raise Failure('CONFIGURATION_MISMATCH', 'Clib profile requires clib-posix-default')
    if mode not in ('e11-a', 'e11-b', 'e12'):
        raise Failure('INVALID_REQUEST', 'Unknown clib mode')
    if mode in ('e11-a', 'e12') and not A_DETECTOR.is_file():
        raise Failure('A_ADAPTER_REQUIRED',
                      'Clib full/incremental detection requires A integration; '
                      'B target-only recheck cannot replace A full clean-build graphs')
    pins = json.loads((ROOT/'labs/e11e12/projects/clib.json').read_text())['commits']
    for key in ('base', 'target'):
        value = request.get(key)
        if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{40}', value) or value not in pins.values():
            raise Failure('INVALID_REQUEST', 'Use an original pinned clib full SHA for '+key)
    if mode == 'e11-a':
        from image_runtime import immutable_image
        immutable_image(request.get('execution_image_id'))
        return
    if not request.get('broken_dockerfile') or not Path(request['broken_dockerfile']).is_file():
        raise Failure('MISSING_INPUT', 'Clib requires a separate broken_dockerfile build-context input')
    if mode == 'e12':
        return
    envelope = json.loads(Path(request['fixed_report']).read_text())
    from pipeline import check_envelope
    check_envelope(envelope, request['target'], 'fixed-md')
    report = envelope['data']
    if report.get('profile') != PROFILE or report.get('schema_version') != 'e8e10-1':
        raise Failure('SCHEMA_MISMATCH', 'Fixed clib report must explicitly declare clib-e3-posix')
    if report.get('commit') != request['target']:
        raise Failure('STALE_REPORT', 'Clib fixed payload belongs to another commit')
    if not isinstance(report.get('findings'), list):
        raise Failure('SCHEMA_MISMATCH', 'Clib findings must be a list')
    for finding in report['findings']:
        if finding.get('type') == 'MISSING' and finding.get('target') != 'clib-configure':
            raise Failure('UNSUPPORTED_TARGET', 'B clib adapter only validates clib-configure')


def check_detection(report, commit, image_id):
    """Bind A's complete observations to this source and inspected runtime."""
    if report.get('commit') != commit:
        raise Failure('STALE_REPORT', 'A clib report belongs to another target')
    if (report.get('schema_version'), report.get('profile'), report.get('configuration_id')) != (
            'e8e10-1', PROFILE, 'clib-posix-default'):
        raise Failure('SCHEMA_MISMATCH', 'Expected A clib POSIX detection report')
    if report.get('execution_image_id') != image_id or report.get('key', {}).get('image_id') != image_id:
        raise Failure('IMAGE_MISMATCH', 'A detection must execute in this task image')
    if not all(isinstance(report.get(k), dict) for k in ('actual', 'declared')) or not isinstance(report.get('findings'), list):
        raise Failure('SCHEMA_MISMATCH', 'Complete A dependency graphs and findings required')


def collect(runtime, project, folder, previous=None):
    data = {'project': str(project), 'out': str(folder)}
    if previous is not None:
        old = folder.parent / (folder.name + '-input-cache.json')
        save(old, previous)
        data['old'] = str(old)
    return runtime.run('a-clib-collect', data)


def compare_detection(incremental, reference):
    # Compare all observed targets before projecting the agreed repair target.
    graph = lambda r, key: {t: sorted(set(ds)) for t, ds in r[key].items()}
    findings = lambda r: sorted((f['type'], f['target'], f['dependency']) for f in r['findings'])
    if (any(graph(incremental, k) != graph(reference, k) for k in ('actual', 'declared'))
            or findings(incremental) != findings(reference)):
        raise Failure('FINDINGS_MISMATCH', 'A clib incremental/full graphs or findings differ')


def project_report(report):
    from a_clib import projected
    return projected(report)


def final_detection(runtime, project, out, target):
    report = collect(runtime, project, out)
    check_detection(report, target, runtime.image_id)
    selected = project_report(report)
    selected['recheck_scope'] = 'clib-configure findings from A full clean build; all-target observations retained'
    selected['other_target_missing'] = sum(f['type'] == 'MISSING' and f['target'] != 'clib-configure'
                                           for f in report['findings'])
    save(out / 'target-findings.json', selected)
    return selected


def snapshot(repo, revision, dest, logs):
    from clib_consumer import clone
    from pipeline import command
    resolved = command(['git', 'rev-parse', '--verify', revision+'^{commit}'], repo,
                       logs/(dest.name+'-resolve.log'))
    if resolved != revision:
        raise Failure('STALE_REPORT', 'Clib checkout does not resolve to the pinned SHA')
    clone(repo, resolved, dest, logs/dest.name)
    return resolved


def build_context(project, broken, out):
    """Stage the environment fault separately, without inventing an upstream commit."""
    shutil.copytree(project, out, ignore=shutil.ignore_patterns('.git', '*.o', '*.d', '__pycache__'))
    raw = Path(broken).read_bytes()
    if (out/'Dockerfile.broken').exists():
        raise Failure('INVALID_REQUEST', 'Do not overwrite an upstream Dockerfile.broken')
    (out/'Dockerfile.broken').write_bytes(raw)
    save(out.parent/'draft-context-provenance.json', {
        'source_commit': (project/'.git/HEAD').read_text().strip(),
        'project': str(project), 'build_context': str(out),
        'overlay': 'Dockerfile.broken', 'overlay_source': str(broken),
        'overlay_sha256': hashlib.sha256(raw).hexdigest(),
        'upstream_commit_modified': False,
        'purpose': 'B environment fault input; not an upstream clib change'})
    return out
