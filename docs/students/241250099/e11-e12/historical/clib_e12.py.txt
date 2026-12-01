"""Five-stage clib integration using the delivered A detector in DRAFT's image."""
import hashlib
import json
from pathlib import Path
import subprocess
import uuid
from pipeline import ROOT, Failure, artifact, save, command


def verify_original(request, repo):
    from consumer import verify_handoff
    manifest = Path(request['a_handoff']).resolve()
    root = manifest.parent
    data = json.loads(manifest.read_text())
    verified = []
    for entry in data['reports']:
        report = (root / entry['report']).resolve()
        if not report.is_relative_to(root):
            raise Failure('UNSAFE_ARTIFACT', 'Original report must stay in the handoff')
        envelope, payload = verify_handoff(repo, entry['commit'], report, entry['sha256'],
                                           root / 'work/a-clib-02/evidence')
        if (envelope.get('execution_image_id') != entry['execution_image_id'] or
                payload.get('execution_image_id') != entry['execution_image_id'] or
                payload.get('configuration_id') != request['configuration_id']):
            raise Failure('IMAGE_MISMATCH', 'Original A image/configuration identity mismatch')
        verified.append(dict(label=entry['label'], commit=entry['commit'], sha256=entry['sha256'],
                             job_id=envelope['job_id'], trace_id=envelope['trace_id'],
                             execution_image_id=entry['execution_image_id']))
    if not {request['base'], request['target']} <= {r['commit'] for r in verified}:
        raise Failure('STALE_REPORT', 'Requested versions absent from original A handoff')
    return {'verified': True, 'reports': verified,
            'manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
            'same_image_reexecution': 'A detection module rerun in this job DRAFT image; original bytes retained'}


def execute(request, out, job_id=None):
    from clib_pipeline import check_request, snapshot, build_context
    from clib_a_adapter import compare
    from consumer import verify_handoff
    from draft_adapter import build
    from image_runtime import ImageRuntime
    job_id = job_id or 'job-' + uuid.uuid4().hex
    trace_id = 'trace-' + uuid.uuid4().hex
    if out.exists() and any(out.iterdir()):
        raise Failure('OUTPUT_EXISTS', 'Use a fresh output directory')
    out.mkdir(parents=True, exist_ok=True)
    result = dict(schema_version='e11e12-1', job_id=job_id, trace_id=trace_id,
                  status='RUNNING', profile='clib-e3-posix', stages=[])
    save(out/'request.json', request)
    runtime = None
    before = None
    target = out/'target-project'

    def stage(name, commit, payload, files):
        envelope = dict(schema_version='e11e12-1', job_id=job_id, trace_id=trace_id,
                        status='SUCCEEDED', kind=name, commit=commit, data=payload,
                        execution_image_id=result['execution_image_id'],
                        artifacts=[artifact(p, out, job_id) for p in files])
        save(out/(name+'.json'), envelope)
        result['stages'].append(dict(name=name, artifact=artifact(out/(name+'.json'), out, job_id)))
        return envelope

    def detect(project, folder, old=None):
        return runtime.run('a-clib-detect', dict(project=str(project), out=str(folder),
                           image_id=runtime.image_id, old=old))

    try:
        check_request(request)
        repo = Path(request['repo']).resolve()
        save(out/'original-a-handoff.json', verify_original(request, repo))
        base = out/'base-project'
        base_sha = snapshot(repo, request['base'], base, out/'logs')
        target_sha = snapshot(repo, request['target'], target, out/'logs')
        result.update(base_commit=base_sha, target_commit=target_sha)
        context = build_context(target, request['broken_dockerfile'], out/'draft-context')
        draft = build(context, Path(request['candidate']).resolve(), out/'draft-build',
                      request.get('expected_output', '2.8.5'), request.get('build_timeout', 600))
        if draft['status'] != 'SUCCEEDED':
            raise Failure('DRAFT_FAILED', draft.get('error', 'Inspect DRAFT logs'))
        result['execution_image_id'] = draft['attempts'][-1]['image_id']
        stage('draft', target_sha, draft, [out/'draft-build/result.json'])
        runtime = ImageRuntime(result['execution_image_id'], out/'runtime')
        result['toolchain'] = runtime.toolchain
        baseline = detect(base, out/'baseline-full')
        save(out/'baseline-report.json', baseline['projected'])
        stage('full-check', base_sha, baseline['projected'],
              [out/'baseline-report.json', out/'baseline-full/all-target-report.json'])
        inc = detect(target, out/'incremental', baseline['all_targets'])
        reference = detect(target, out/'target-reference')
        save(out/'comparison.json', compare(inc['all_targets'], reference['all_targets']))
        current = inc['projected']
        save(out/'incremental-report.json', current)
        stage('incremental-check', target_sha, current,
              [out/'incremental-report.json', out/'incremental/all-target-report.json', out/'comparison.json'])
        digest = artifact(out/'incremental-check.json', out, job_id)['sha256']
        verify_handoff(repo, target_sha, out/'incremental-check.json', digest, out)
        save(out/'input-handoff.json', dict(verified=True, producer_job_id=job_id, trace_id=trace_id,
             target_commit=target_sha, report_sha256=digest,
             producer='Delivered A detection module executed inside DRAFT image',
             original_handoff=artifact(out/'original-a-handoff.json', out, job_id)))
        before = (target/'Makefile').read_bytes()
        response = runtime.run('clib-patch', dict(project=str(target), report=current))
        if not response['diff']:
            raise Failure('NO_MISSING_DEPENDENCY', 'Do not count an empty patch as repair')
        (out/'candidate.patch').write_text(response['diff'])
        save(out/'repair-plan.json', response['edits'])
        stage('repair', target_sha, dict(edits=response['edits'],
              input_report=artifact(out/'incremental-check.json', out, job_id)),
              [out/'candidate.patch', out/'repair-plan.json'])
        verdict = runtime.run('clib-validate', dict(project=str(target), patch=str(out/'candidate.patch'),
                              out=str(out/'validation')))
        if not verdict['accepted']:
            raise Failure('REPAIR_REJECTED', str(verdict))
        final = detect(target, out/'final-a-full')['projected']
        if any(f['type'] == 'MISSING' for f in final['findings']):
            raise Failure('RECHECK_FAILED', 'A clean-build target recheck still has MD')
        rd = lambda r: sorted((f['target'], f['dependency']) for f in r['findings'] if f['type']=='REDUNDANT')
        if rd(current) != rd(final):
            raise Failure('RD_CHANGED', 'Repair must preserve original redundant dependencies')
        stage('recheck', target_sha, dict(validation=verdict, findings=final['findings'],
              no_missing=True, redundant_preserved=True, recheck_scope='A clean-build, clib-configure projection'),
              [out/'validation/validation.json', out/'final-a-full/all-target-report.json'])
        result.update(status='SUCCEEDED', original_project_unchanged=not command(
            ['git','status','--porcelain'], repo, out/'logs/original-status.log'),
            execution_scope='B cloud reexecution of delivered A modules; remote A attendance not asserted')
    except (Failure, ValueError, OSError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        if before is not None:
            (target/'Makefile').write_bytes(before)
        result.update(status='TIMED_OUT' if isinstance(exc, subprocess.TimeoutExpired) else 'FAILED',
                      error=dict(code=getattr(exc,'code','EXECUTION_FAILED'), message=str(exc)))
    result['artifacts'] = [artifact(p,out,job_id) for p in sorted(out.rglob('*'))
                           if p.is_file() and '.git' not in p.parts and not p.is_symlink()]
    save(out/'result.json', result)
    return result
