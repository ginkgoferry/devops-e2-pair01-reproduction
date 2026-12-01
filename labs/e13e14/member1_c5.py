"""Exercise an incomplete clib repair in an isolated target clone."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import uuid

from runtime_http import Dispatch

import sys
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'labs/e11e12'))
from clib_consumer import clone, patch
from pipeline import Failure, save


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(['git', *args], cwd=repo, text=True).strip()


def execute(repo, baseline, out):
    repo, baseline, out = (Path(p).resolve() for p in (repo, baseline, out))
    if out.exists() or not out.is_relative_to((ROOT/'work').resolve()):
        raise Failure('OUTPUT_EXISTS', 'Use a new directory below work/')
    record = json.loads((baseline/'result.json').read_text())
    if record.get('status') != 'SUCCEEDED' or record.get('profile') != 'clib-e3-posix':
        raise Failure('INVALID_BASELINE', 'Use a successful real clib baseline')
    target = record['target_commit']
    report = json.loads((baseline/'incremental-report.json').read_text())
    if report.get('commit') != target:
        raise Failure('STALE_REPORT', 'Baseline report belongs to another target')
    missing = [f for f in report['findings'] if f['type']=='MISSING' and
               f['target']=='clib-configure' and f['dependency']=='src/common/clib-settings.c']
    if len(missing) != 1 or not any(f['type']=='MISSING' and f['dependency']=='src/version.h'
                                    for f in report['findings']):
        raise Failure('INVALID_BASELINE', 'Expected original C0 source and header findings')
    if git(repo, 'rev-parse', '--verify', target+'^{commit}') != target:
        raise Failure('STALE_REPORT', 'Original clib commit missing')
    original_status = git(repo, 'status', '--porcelain')
    original_head = git(repo, 'rev-parse', 'HEAD')
    original_files = {name: sha(repo/name) for name in git(repo, 'ls-files').splitlines()}
    original_makefile = sha(repo/'Makefile')
    out.mkdir(parents=True)
    project = out/'target-project'
    clone(repo, target, project, out/'logs')
    before = sha(project/'Makefile')
    incomplete = dict(report, findings=missing)
    diff, edits = patch(project, incomplete)
    if not diff or len(edits) != 1:
        raise Failure('INVALID_FIXTURE', 'Incomplete source-only patch was not generated')
    patch_file = out/'incomplete.patch'
    patch_file.write_text(diff)
    identity = {'job_id':'job-'+uuid.uuid4().hex, 'trace_id':'trace-'+uuid.uuid4().hex}
    save(out/'identity.json', identity)
    save(out/'draft.json', {'status':'SUCCEEDED',
         'execution_image_id':record['execution_image_id']})
    runtime = Dispatch(out).runtime(record['execution_image_id'], out/'runtime')
    verdict = runtime.run('clib-validate', {'project':str(project),
                                            'patch':str(patch_file), 'out':str(out/'validation')})
    after = sha(project/'Makefile')
    expected_checks = {'patch_applies':True, 'build':True, 'test':True,
                       'source_change':True, 'header_change':False, 'no_missing':False}
    preserved = (original_head == git(repo, 'rev-parse', 'HEAD') and
                 original_files == {name: sha(repo/name) for name in git(repo, 'ls-files').splitlines()})
    result = {'status':'PASSED' if verdict.get('accepted') is False and
              verdict.get('rollback') is True and verdict.get('error') is None and
              verdict.get('checks') == expected_checks and preserved and
              verdict.get('source_unchanged') is True and before == after and
              original_makefile == sha(repo/'Makefile') and
              original_status == git(repo,'status','--porcelain') else 'FAILED',
              'target_commit':target, 'baseline_job_id':record['job_id'],
              **identity, 'expected_checks':expected_checks,
              'original_head_before':original_head,
              'original_head_after':git(repo, 'rev-parse', 'HEAD'),
              'original_tracked_files':len(original_files),
              'all_original_tracked_files_unchanged':preserved,
              'baseline_trace_id':record['trace_id'],
              'execution_image_id':record['execution_image_id'],
              'patch_sha256':sha(patch_file), 'injected_fault':'omit all missing headers',
              'original_makefile_sha256_before':original_makefile,
              'original_makefile_sha256_after':sha(repo/'Makefile'),
              'clone_makefile_sha256_before':before,
              'clone_makefile_sha256_after':after,
              'original_git_status_before':original_status,
              'original_git_status_after':git(repo,'status','--porcelain'),
              'validation':verdict}
    save(out/'result.json',result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args()
    result=execute(a.repo,a.baseline,a.out)
    print(json.dumps(result,ensure_ascii=False))
    return 0 if result['status']=='PASSED' else 1


if __name__=='__main__':
    raise SystemExit(main())
