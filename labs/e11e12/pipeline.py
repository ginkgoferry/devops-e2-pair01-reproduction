"""Compose the existing E5-E10 teaching components using versioned artifacts."""
import argparse
import hashlib
import json
import re
import subprocess
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / 'labs/e8e10'), str(ROOT / 'labs/e11e12/vendor'), '/app']
from lab import scan, patch, validate

class Failure(ValueError):
    def __init__(self, code, message):
        self.code = code
        super().__init__(message)

def save(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def artifact(path, out, job_id):
    return {'uri': f'artifact://{job_id}/{path.relative_to(out).as_posix()}',
            'sha256': hashlib.sha256(path.read_bytes()).hexdigest(), 'bytes':path.stat().st_size}

def check_envelope(report, commit, kind=None):
    if report.get('schema_version') != 'e11e12-1':
        raise Failure('SCHEMA_MISMATCH', 'Expected e11e12-1')
    if report.get('commit') != commit:
        raise Failure('STALE_REPORT', 'Report belongs to another commit')
    if report.get('status') != 'SUCCEEDED':
        raise Failure('UPSTREAM_FAILED', 'Upstream stage did not succeed')
    if kind and report.get('kind') != kind:
        raise Failure('ARTIFACT_TYPE_MISMATCH', kind)

def load_artifact(path, expected_sha256):
    data=path.read_bytes()
    if hashlib.sha256(data).hexdigest()!=expected_sha256:
        raise Failure('ARTIFACT_HASH_MISMATCH','Artifact content changed during transfer')
    return json.loads(data)

def command(argv, cwd, log):
    log.parent.mkdir(parents=True, exist_ok=True)
    p = subprocess.run(argv, cwd=cwd, capture_output=True, text=True, timeout=120)
    log.write_text(p.stdout+p.stderr, encoding='utf-8')
    if p.returncode:
        raise Failure('COMMAND_FAILED', f'{argv[0]} failed; see {log.name}')
    return p.stdout.strip()

def snapshot(repo, revision, dest, logs):
    sha = command(['git','rev-parse','--verify',revision+'^{commit}'], repo, logs/(dest.name+'-resolve.log'))
    command(['git','clone','--no-hardlinks','--no-checkout',str(repo),str(dest)], repo, logs/(dest.name+'-clone.log'))
    command(['git','checkout','--detach',sha], dest, logs/(dest.name+'-checkout.log'))
    # E8-E10 profile; fail early instead of silently ignoring other targets.
    names = {p.name for p in dest.glob('*.c')}
    if names != {'main.c','helper.c'} or not (dest/'config.h').is_file():
        raise Failure('UNSUPPORTED_PROJECT', 'Expected main.c/helper.c/config.h and explicit Make rules')
    return sha

def full(project, folder):
    from buildchecker.fullcheck import full_check
    report = full_check(project, folder)
    if report.get('status') != 'SUCCEEDED':
        raise Failure('FULL_CHECK_FAILED', str(report.get('error', report.get('error_code'))))
    return report

def normalized(findings):
    return sorted((f['type'],f['target'],f['dependency']) for f in findings if f['target'] in ('main.o','helper.o'))

def _analysis_tools_only_missing(runtime_evidence):
    probe_result = runtime_evidence / '00-probe' / 'result.json'
    if not probe_result.is_file():
        return None
    try:
        data = json.loads(probe_result.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    error = data.get('error', '')
    prefix = 'MISSING_RUNTIME_TOOLS: '
    if data.get('status') != 'FAILED' or not isinstance(error, str) or not error.startswith(prefix):
        return None
    missing = {item.strip() for item in error[len(prefix):].split(',') if item.strip()}
    if missing and missing <= {'git', 'strace'}:
        return error
    return None

def execute(request, out, job_id=None, *, runtime_factory=None, draft_builder=None):
    job_id = job_id or 'job-'+uuid.uuid4().hex
    trace_id = 'trace-'+uuid.uuid4().hex
    if out.exists() and any(out.iterdir()):
        raise Failure('OUTPUT_EXISTS', 'Use a fresh output directory')
    out.mkdir(parents=True, exist_ok=True)
    result = {'schema_version':'e11e12-1','job_id':job_id,'trace_id':trace_id,'status':'RUNNING','stages':[]}
    runtime = None
    save(out/'request.json',request)
    save(out/'identity.json',{'job_id':job_id,'trace_id':trace_id})
    def stage(name, commit, payload, files=()):
        envelope = {'schema_version':'e11e12-1','job_id':job_id,'trace_id':trace_id,'kind':name,
                    'commit':commit,'status':'SUCCEEDED','data':payload,
                    'artifacts':[artifact(p,out,job_id) for p in files]}
        if runtime:
            envelope['execution_image_id'] = runtime.image_id
        elif name == 'draft':
            envelope['execution_image_id'] = payload['attempts'][-1]['image_id']
        save(out/(name+'.json'),envelope)
        result['stages'].append({'name':name,'artifact':artifact(out/(name+'.json'),out,job_id)})
        return envelope
    before = None
    try:
        mode=request['mode']
        if mode not in ('e11-a','e11-b','e12'):
            raise Failure('INVALID_REQUEST','Unknown mode')
        profile = request.get('profile', 'classroom')
        if profile not in ('classroom', 'clib-e3-posix'):
            raise Failure('INVALID_REQUEST', 'Unknown project profile')
        clib = profile == 'clib-e3-posix'
        if clib:
            import clib_pipeline
            clib_pipeline.check_request(request)
            result.update(profile=profile, verification_scope=(
                'B_TARGET_RECHECK_NOT_A_FULL_CLEAN_GRAPH' if mode == 'e11-b' else
                'A full clean-build detection; B repairs clib-configure; all-target findings retained'))
        repo=Path(request['repo']).resolve()
        if not repo.is_dir():
            raise Failure('INVALID_REQUEST','Repository missing')
        base=out/'base-project'; target=out/'target-project'
        take_snapshot = clib_pipeline.snapshot if clib else snapshot
        base_sha=take_snapshot(repo,request['base'],base,out/'logs')
        target_sha=take_snapshot(repo,request['target'],target,out/'logs')
        result.update(base_commit=base_sha,target_commit=target_sha)
        if mode in ('e11-b','e12'):
            from draft_adapter import build as default_build
            build = draft_builder or default_build
            candidate=Path(request['candidate']).resolve()
            context = clib_pipeline.build_context(target, request['broken_dockerfile'], out/'draft-context') if clib else target
            draft=build(context,candidate,out/'draft-build',request.get('expected_output','2.8.5' if clib else '1'),request.get('build_timeout',600))
            if draft['status']!='SUCCEEDED':
                raise Failure('DRAFT_FAILED',draft.get('error','Inspect draft-build logs'))
            stage('draft',target_sha,draft,[out/'draft-build/result.json'])
            from image_runtime import ImageRuntime
            draft_image_id = draft['attempts'][-1]['image_id']
            result['draft_image_id'] = draft_image_id
            try:
                runtime = (runtime_factory or ImageRuntime)(draft_image_id, out/'runtime')
                result['execution_image_id'] = runtime.image_id
                result['toolchain'] = runtime.toolchain
            except ValueError as exc:
                probe_error = (
                    _analysis_tools_only_missing(out/'runtime')
                    if not clib and runtime_factory is None and getattr(exc, 'code', None) == 'RUNTIME_FAILED'
                    else None
                )
                if not probe_error:
                    raise
                runtime = None
                result['runtime_fallback'] = {
                    'reason': probe_error,
                    'draft_image_id': draft_image_id,
                    'analysis_runtime': 'control-container',
                    'probe_evidence': 'runtime/00-probe/result.json',
                }
        elif clib and mode == 'e11-a':
            from image_runtime import ImageRuntime
            runtime = (runtime_factory or ImageRuntime)(request['execution_image_id'], out/'runtime')
            result.update(execution_image_id=runtime.image_id, toolchain=runtime.toolchain)
        if mode in ('e11-a','e12'):
            if clib:
                old = clib_pipeline.collect(runtime, base, out/'baseline-a')
                clib_pipeline.check_detection(old, base_sha, runtime.image_id)
                save(out/'baseline-cache.json', old)
                baseline = stage('full-check', base_sha, old, [out/'baseline-cache.json',
                    out/'baseline-a/full/actual-graph.json', out/'baseline-a/full/findings.json'])
                check_envelope(baseline, base_sha, 'full-check')
                detected = clib_pipeline.collect(runtime, target, out/'incremental-a', old)
                reference = clib_pipeline.collect(runtime, target, out/'target-a-reference')
                for report in (detected, reference):
                    clib_pipeline.check_detection(report, target_sha, runtime.image_id)
                clib_pipeline.compare_detection(detected, reference)
                current = clib_pipeline.project_report(detected)
                save(out/'incremental-report.json', current)
                # Preserve the existing E12 download contract with the actual A reference bytes.
                reference_file = out/'target-full/findings.json'
                reference_file.parent.mkdir(parents=True)
                reference_file.write_bytes((out/'target-a-reference/full/findings.json').read_bytes())
                save(out/'a-comparison.json', {'all_targets_equal': True,
                    'reused': detected['reused'], 'refreshed': detected['refreshed'],
                    'execution_image_id': runtime.image_id})
                md_envelope = stage('incremental-check', target_sha, current,
                    [out/'incremental-report.json', reference_file, out/'a-comparison.json',
                     out/'incremental-a/all-target-report.json', out/'target-a-reference/all-target-report.json'])
            else:
                base_full=(runtime.full if runtime else full)(base,out/'baseline-full')
                old=(runtime.scan if runtime else scan)(base)
                edges=json.loads((out/'baseline-full/actual-graph.json').read_text())
                projected={t:sorted({e['dependency'] for e in edges if e['target']==t}) for t in ('main.o','helper.o')}
                if projected != old['actual']:
                    raise Failure('GRAPH_MISMATCH','BuildChecker baseline differs from GCC observations')
                old['actual']=projected
                save(out/'baseline-cache.json',old)
                baseline=stage('full-check',base_sha,base_full,[out/'baseline-full/actual-graph.json',out/'baseline-full/findings.json',out/'baseline-cache.json'])
                check_envelope(baseline,base_sha,'full-check')
                current=(runtime.scan if runtime else scan)(target,old)
                save(out/'incremental-report.json',current)
                reference=(runtime.full if runtime else full)(target,out/'target-full')
                if normalized(reference['findings']) != normalized(current['findings']):
                    raise Failure('FINDINGS_MISMATCH','Incremental/full object-target findings differ')
                md_envelope=stage('incremental-check',target_sha,current,[out/'incremental-report.json',out/'target-full/findings.json'])
            from consumer import verify_handoff
            verify_handoff(repo,target_sha,out/'incremental-check.json',
                           result['stages'][-1]['artifact']['sha256'],out)
            save(out/'input-handoff.json',{'verified':True,'producer_job_id':job_id,
                 'trace_id':trace_id,'target_commit':target_sha,
                 'report_sha256':result['stages'][-1]['artifact']['sha256']})
        else:
            # E11-B still consumes a fixed MD input, separately from A's live output.
            fixed=Path(request['fixed_report'])
            expected_fixed_sha = request.get('fixed_report_sha256')
            if not isinstance(expected_fixed_sha, str) or not re.fullmatch(r'[0-9a-f]{64}', expected_fixed_sha):
                raise Failure('SCHEMA_MISMATCH', 'fixed_report_sha256 is required for E11-B')
            envelope=load_artifact(fixed, expected_fixed_sha)
            check_envelope(envelope,target_sha,'fixed-md')
            current=envelope['data']
            if current.get('commit') != target_sha:
                raise Failure('STALE_REPORT','Fixed report data commit mismatch')
            source = envelope.get('source_report')
            if not isinstance(source, dict) or not all(isinstance(source.get(k), str) and source[k]
                                                       for k in ('job_id', 'trace_id', 'uri', 'sha256')):
                raise Failure('SCHEMA_MISMATCH', 'A source_report identity is required')
            if not re.fullmatch(r'[0-9a-f]{64}', source['sha256']):
                raise Failure('SCHEMA_MISMATCH', 'A source report SHA256 is required')
            upstream_image = envelope.get('execution_image_id') or current.get('execution_image_id')
            effective_image = runtime.image_id if runtime else result.get('draft_image_id')
            if upstream_image is not None and upstream_image != effective_image:
                raise Failure('IMAGE_MISMATCH', 'B runtime must match A report execution_image_id')
            save(out/'fixed-md-input.json',envelope)
            result['input_handoff']={'verified':True,'producer_job_id':source['job_id'],
                'producer_trace_id':source['trace_id'],'source_report_sha256':source['sha256'],
                'fixed_report_sha256':expected_fixed_sha,'target_commit':target_sha,
                'consumer_job_id':job_id,'consumer_trace_id':trace_id}
            md_envelope=stage('fixed-md',target_sha,current,[out/'fixed-md-input.json'])
        if mode in ('e11-b','e12'):
            reference=result['stages'][-1]['artifact']
            md_envelope=load_artifact(out/(md_envelope['kind']+'.json'),reference['sha256'])
            check_envelope(md_envelope,target_sha)
            current=md_envelope['data']
            before=(target/'Makefile').read_bytes()
            if clib:
                response=runtime.run('clib-patch', {'project':str(target), 'report':current})
                diff,edits=response['diff'],response['edits']
            else:
                diff,edits=(runtime.patch if runtime else patch)(target,current)
            if not diff:
                raise Failure('NO_MISSING_DEPENDENCY','No MD to repair')
            patchfile=out/'candidate.patch';patchfile.write_text(diff,encoding='utf-8')
            save(out/'repair-plan.json',edits)
            stage('repair',target_sha,{'edits':edits,'input_report':artifact(out/(md_envelope['kind']+'.json'),out,job_id)},[patchfile,out/'repair-plan.json'])
            verdict=runtime.run('clib-validate', {'project':str(target), 'patch':str(patchfile), 'out':str(out/'validation')}) if clib else (runtime.validate if runtime else validate)(target,patchfile,out/'validation')
            if not verdict['accepted']:
                raise Failure('REPAIR_REJECTED',str(verdict))
            if clib and mode == 'e12':
                final = clib_pipeline.final_detection(runtime, target, out/'final-full', target_sha)
            else:
                final=runtime.run('clib-full', {'project':str(target), 'out':str(out/'final-full')}) if clib else (runtime.full if runtime else full)(target,out/'final-full')
            if any(f['type']=='MISSING' for f in final['findings']):
                (target/'Makefile').write_bytes(before)
                raise Failure('RECHECK_FAILED','MD remains; working-copy declaration restored')
            files=[out/'validation/validation.json',out/('final-full/full/findings.json' if clib and mode == 'e12' else 'final-full/findings.json')]
            if clib:
                files.append(out/'final-full/target-findings.json')
            stage('recheck',target_sha,{'validation':verdict,'findings':final['findings'],
                'other_target_missing':final.get('other_target_missing',0),
                'recheck_scope':final.get('recheck_scope','full'), 'patched_makefile_sha256':hashlib.sha256((target/'Makefile').read_bytes()).hexdigest()},files)
        result['status']='SUCCEEDED'
    except (Failure,ValueError,OSError,KeyError,subprocess.TimeoutExpired) as exc:
        if before is not None:
            (target/'Makefile').write_bytes(before)
        result.update(status='TIMED_OUT' if isinstance(exc,subprocess.TimeoutExpired) else 'FAILED',error={'code':getattr(exc,'code','EXECUTION_FAILED'),'message':str(exc)})
    result['artifacts']=[artifact(p,out,job_id) for p in sorted(out.rglob('*')) if p.is_file() and '.git' not in p.parts and not p.is_symlink()]
    save(out/'result.json',result)
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('--request',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();r=execute(json.loads(a.request.read_text(encoding='utf-8')),a.out.resolve());print(json.dumps(r,ensure_ascii=False,indent=2));return 0 if r['status']=='SUCCEEDED' else 1

if __name__=='__main__':raise SystemExit(main())
