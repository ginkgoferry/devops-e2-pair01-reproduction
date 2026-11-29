"""Public B-track integration of the pinned clib project, preserving upstream Git."""
import hashlib
import json
from pathlib import Path
import re
import shutil
from pipeline import ROOT, Failure, save

PROFILE = 'clib-e3-posix'


def check_request(request):
    if request['mode'] not in ('e11-b', 'e12'):
        raise Failure('A_ADAPTER_REQUIRED',
                      'Clib full/incremental detection requires A integration; '
                      'B target-only recheck cannot replace A full clean-build graphs')
    pins = json.loads((ROOT/'labs/e11e12/projects/clib.json').read_text())['commits']
    for key in ('base', 'target'):
        value = request.get(key)
        if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{40}', value) or value not in pins.values():
            raise Failure('INVALID_REQUEST', 'Use an original pinned clib full SHA for '+key)
    if not request.get('broken_dockerfile') or not Path(request['broken_dockerfile']).is_file():
        raise Failure('MISSING_INPUT', 'Clib requires a separate broken_dockerfile build-context input')
    if request['mode'] == 'e12':
        if not request.get('a_handoff'):
            raise Failure('A_ADAPTER_REQUIRED', 'Original A handoff manifest required for E12')
        if request.get('configuration_id') != 'clib-posix-default':
            raise Failure('CONFIGURATION_MISMATCH', 'Use the A-group clib-posix-default configuration')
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
