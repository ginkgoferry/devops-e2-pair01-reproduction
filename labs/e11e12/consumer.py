"""B-side offline consumer. Authenticate transferred bytes before touching a clone."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit, unquote
from pipeline import Failure, check_envelope, load_artifact, save, snapshot
from lab import patch, validate, run


def verify_handoff(repo, target, report, sha256, bundle):
    repo, report, bundle = (Path(p).resolve() for p in (repo, report, bundle))
    # No source checkout, patch, or output writes until the complete handoff passes.
    envelope = load_artifact(report, sha256)
    if not isinstance(envelope, dict):
        raise Failure('SCHEMA_MISMATCH', 'Report must be an object')
    check_envelope(envelope, target, 'incremental-check')
    if not all(isinstance(envelope.get(k), str) and envelope[k] for k in ('job_id','trace_id')):
        raise Failure('SCHEMA_MISMATCH', 'job_id and trace_id required')
    current = envelope.get('data')
    if not isinstance(current, dict) or current.get('commit') != target:
        raise Failure('STALE_REPORT', 'Inner report commit mismatch')
    if current.get('schema_version') != 'e8e10-1':
        raise Failure('SCHEMA_MISMATCH', 'Expected inner e8e10-1 dependency report')
    if not isinstance(current.get('findings'), list):
        raise Failure('SCHEMA_MISMATCH', 'findings must be a list')
    for finding in current['findings']:
        if not isinstance(finding, dict) or finding.get('type') not in ('MISSING', 'REDUNDANT') or not all(isinstance(finding.get(k), str) and finding[k] for k in ('target', 'dependency')):
            raise Failure('SCHEMA_MISMATCH', 'Invalid finding')
    refs = envelope.get('artifacts')
    if not isinstance(refs, list) or not refs:
        raise Failure('SCHEMA_MISMATCH', 'Transferred artifacts required')
    bound = False
    for ref in refs:
        if not isinstance(ref, dict) or not isinstance(ref.get('uri'), str):
            raise Failure('SCHEMA_MISMATCH', 'Invalid artifact')
        uri = urlsplit(ref['uri']); name = unquote(uri.path).lstrip('/')
        rel = PurePosixPath(name)
        path = (bundle / name).resolve()
        if uri.query or uri.fragment or '\\' in name or uri.path.startswith('//'):
            raise Failure('UNSAFE_ARTIFACT', 'Artifact URI must be canonical and relative')
        if uri.scheme != 'artifact' or uri.netloc != envelope.get('job_id') or not name or '..' in rel.parts or '.git' in rel.parts or not path.is_relative_to(bundle) or not path.is_file():
            raise Failure('UNSAFE_ARTIFACT', 'Artifact URI must name a file in this job bundle')
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != ref.get('sha256') or len(raw) != ref.get('bytes'):
            raise Failure('ARTIFACT_HASH_MISMATCH', ref['uri'])
        if rel.name == 'incremental-report.json':
            if json.loads(raw) != current:
                raise Failure('ARTIFACT_HASH_MISMATCH', 'Envelope data differs from transferred report')
            bound = True
    if not bound:
        raise Failure('SCHEMA_MISMATCH', 'incremental-report.json required')
    if run(['git', 'rev-parse', '--verify', target+'^{commit}'], repo).strip() != target:
        raise Failure('STALE_REPORT', 'Use the complete target SHA')
    return envelope, current


def consume(repo, target, report, sha256, bundle, out, image_id=None, profile=None):
    repo, report, bundle, out = (Path(p).resolve() for p in (repo, report, bundle, out))
    envelope, current = verify_handoff(repo, target, report, sha256, bundle)
    selected_profile = profile or current.get('profile')
    clib = selected_profile == 'clib-e3-posix'
    if clib and current.get('profile') != selected_profile:
        raise Failure('SCHEMA_MISMATCH', 'Clib report must explicitly declare its profile')
    if clib and not (image_id or envelope.get('execution_image_id')):
        raise Failure('INVALID_IMAGE_ID', 'Clib consumption requires its DRAFT image')
    # An upstream image identity is a contract, including when --image-id is omitted.
    image_id = image_id or envelope.get('execution_image_id')
    if image_id is not None and envelope.get('execution_image_id') != image_id:
        raise Failure('IMAGE_MISMATCH', 'Consumer image must match upstream execution_image_id')
    if out.exists():
        raise Failure('OUTPUT_EXISTS', 'Use a new output directory')
    runtime = None
    if image_id is not None:
        from image_runtime import ImageRuntime
        runtime = ImageRuntime(image_id, out / 'runtime')
    # Keep the original repository byte-for-byte unchanged, including accepted runs.
    project = out/'project'
    if clib:
        from clib_consumer import clone
        clone(repo, target, project, out/'logs')
    else:
        snapshot(repo, target, project, out/'logs')
    before = (project/'Makefile').read_bytes()
    save(out/'input-envelope.json', envelope)
    if clib:
        response=runtime.run('clib-patch', {'project':str(project),'report':current})
        diff,edits=response['diff'],response['edits']
    else:
        diff, edits = runtime.patch(project, current) if runtime else patch(project, current)
    if not diff:raise Failure('NO_MISSING_DEPENDENCY','No candidate edits; do not count an empty patch as repair')
    (out/'candidate.patch').write_text(diff)
    save(out/'repair-plan.json', edits)
    if clib:
        verdict=runtime.run('clib-validate', {'project':str(project),'patch':str(out/'candidate.patch'),'out':str(out/'validation')})
        final=runtime.run('clib-full', {'project':str(project),'out':str(out/'final-full')}) if verdict['accepted'] else None
    else:
        verdict = (runtime.validate if runtime else validate)(project, out/'candidate.patch', out/'validation')
        final = runtime.full(project, out/'final-full') if runtime and verdict['accepted'] else None
    if final and any(f['type'] == 'MISSING' for f in final['findings']):
        (project/'Makefile').write_bytes(before)
        save(out/'recheck-failure.json', {'error':'RECHECK_FAILED','source_unchanged':True,'findings':final['findings']})
        raise Failure('RECHECK_FAILED', 'MD remains after independent same-image consumption')
    result = {'schema_version':'e11e12-1', 'kind':'b-consumption', 'job_id':envelope.get('job_id'),
              'trace_id':envelope.get('trace_id'), 'commit':target, 'input_sha256':sha256,
              'status':'SUCCEEDED' if verdict['accepted'] else 'FAILED', 'validation':verdict}
    if runtime:
        result.update(execution_image_id=runtime.image_id, final_findings=final['findings'] if final else None)
    save(out/'result.json', result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('repo','target','report','sha256','bundle','out'):
        p.add_argument('--'+name, required=True)
    p.add_argument('--profile', choices=['clib-e3-posix'], help='Original clib E3 shared BINS adapter')
    p.add_argument('--image-id', help='Use the upstream immutable DRAFT image for patch/validation/recheck')
    a=p.parse_args()
    try:
        r=consume(**vars(a)); print(json.dumps(r,ensure_ascii=False)); return 0 if r['status']=='SUCCEEDED' else 1
    except (ValueError,OSError,KeyError,TypeError) as ex:
        print(json.dumps({'status':'FAILED','error':{'code':getattr(ex,'code','INVALID_HANDOFF'),'message':str(ex)}})); return 1

if __name__=='__main__': raise SystemExit(main())
