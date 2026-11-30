"""A-only real clib clean-build detector and conservative history cache.

No project rewrite, prebuilt prerequisites, or fixed findings are used. Every
changed tracked byte invalidates the entire cached graph. This trades reuse for
soundness until clib-specific command/directive invalidation is implemented.
"""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import time
import uuid
from pipeline import artifact, check_envelope, save, Failure

ROOT = Path(__file__).resolve().parents[2]
PIN = {'C0':'29b81162e796c6efa45d2ad42db8b191a04f771f',
       'C1':'2e8f12fe76f21fb5f0fb09338f06743a17a7592e',
       'C2':'99a5d33a1b597267b22374edd5b0eef9ce3d1275'}
TARGET = 'clib-configure'


def git(p, *args):
    return subprocess.check_output(['git', *args], cwd=p).decode().strip()


def cache_key(project):
    names = subprocess.check_output(['git','ls-files','-z'],cwd=project).decode().split('\0')
    hashes = {}
    for name in filter(None, names):
        p = project/name
        if p.is_symlink() or not p.is_file():
            raise Failure('UNSAFE_INPUT', name)
        hashes[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return {'files':hashes, 'compiler':subprocess.check_output(['cc','--version']).decode(),
            'curl':subprocess.check_output(['curl-config','--version']).decode(),
            'image_id':os.environ['A_EXECUTION_IMAGE_ID'],
            'configuration_id':'clib-posix-default','target':TARGET}


def collect(project, out, old=None):
    start = time.perf_counter()
    key = cache_key(project)
    if old and old['key'] == key:
        actual, declared, findings = old['actual'], old['declared'], old['findings']
        reused, refreshed = sorted(actual), []
        source = 'verified prior clean-build cache'
    else:
        path = ROOT/'labs/e11e12/environment/services/buildchecker/buildchecker/fullcheck.py'
        spec = importlib.util.spec_from_file_location('a_fullcheck', path)
        detector = importlib.util.module_from_spec(spec);spec.loader.exec_module(detector)
        result = detector.full_check(project, out/'full', build_command='make clib-configure',
                                     timeout=300, allow_gcc_depfiles=True)
        if result['status'] != 'SUCCEEDED':
            raise Failure('CLIB_FULL_FAILED', str(result))
        actual, declared = {}, {}
        for filename, graph in [('actual-graph.json',actual),('declared-graph.json',declared)]:
            for edge in json.loads((out/'full'/filename).read_text()):
                graph.setdefault(edge['target'],[]).append(edge['dependency'])
            for t in graph: graph[t] = sorted(set(graph[t]))
        findings = result['findings']
        reused, refreshed = [], sorted(actual)
        source = 'real clean make clib-configure under strace, including prerequisite compilation'
    prior = {(f['type'],f['target'],f['dependency']) for f in old['findings']} if old else set()
    now = {(f['type'],f['target'],f['dependency']) for f in findings}
    report = {'schema_version':'e8e10-1','profile':'clib-e3-posix',
              'commit':git(project,'rev-parse','HEAD'),'configuration_id':'clib-posix-default',
              'execution_image_id':os.environ['A_EXECUTION_IMAGE_ID'], 'key':key,
              'actual':actual,'declared':declared,'findings':findings,'reused':reused,'refreshed':refreshed,
              'added':[list(x) for x in sorted(now-prior)],'resolved':[list(x) for x in sorted(prior-now)],
              'baseline_source':source,'elapsed_s':time.perf_counter()-start}
    save(out/'all-target-report.json',report)
    return report


def projected(report):
    # B's repair adapter owns only this executable. Full graphs stay archived.
    return dict(report, actual={TARGET:report['actual'].get(TARGET,[])},
                declared={TARGET:report['declared'].get(TARGET,[])},
                findings=[f for f in report['findings'] if f['target']==TARGET],
                finding_scope='clib-configure recipe; full build evidence includes all observed targets')


def execute(repo, out):
    out.mkdir(parents=True,exist_ok=False)
    job, trace = 'job-'+uuid.uuid4().hex, 'trace-'+uuid.uuid4().hex
    previous = None
    for label, sha in PIN.items():
        p = out/label/'project';p.parent.mkdir()
        subprocess.run(['git','clone','--no-hardlinks','--no-checkout',str(repo),str(p)],check=True,capture_output=True)
        subprocess.run(['git','checkout','--detach',sha],cwd=p,check=True,capture_output=True)
        if git(p,'rev-parse','HEAD') != sha: raise Failure('STALE_REPORT',label)
        folder = out/label
        inc = collect(p,folder/'incremental',previous)
        ref = collect(p,folder/'reference')
        # Evidence PIDs differ; compare complete semantic edge/finding sets.
        norm = lambda r: sorted((f['type'],f['target'],f['dependency']) for f in r['findings'])
        assert inc['actual']==ref['actual'] and inc['declared']==ref['declared'] and norm(inc)==norm(ref)
        reuse = collect(p,folder/'same-commit',inc)
        assert reuse['reused'] and not reuse['refreshed']
        payload = projected(inc)
        save(folder/'incremental-report.json',payload)
        envelope = {'schema_version':'e11e12-1','job_id':job,'trace_id':trace,
                    'kind':'incremental-check','status':'SUCCEEDED','commit':sha,'data':payload,
                    'execution_image_id':os.environ['A_EXECUTION_IMAGE_ID'],
                    'artifacts':[artifact(folder/'incremental-report.json',out,job)]}
        check_envelope(envelope,sha,'incremental-check')
        save(folder/'incremental-check.json',envelope)
        save(folder/'full-check.json',dict(envelope,kind='full-check',data=projected(ref),
             artifacts=[artifact(folder/'reference/all-target-report.json',out,job)]))
        digest = hashlib.sha256((folder/'incremental-check.json').read_bytes()).hexdigest()
        (folder/'incremental-check.sha256').write_text(digest+'\n')
        save(folder/'comparison.json',{'passed':True,'all_targets_equal':True,
                'same_commit_reused':reuse['reused'],'changed_commit_refreshed':inc['refreshed']})
        previous = inc
    c0 = json.loads((out/'C0/incremental-report.json').read_text())
    assert any(f['type']=='MISSING' and f['dependency']=='src/common/clib-settings.c' for f in c0['findings'])
    save(out/'result.json',{'status':'SUCCEEDED','job_id':job,'trace_id':trace,'commits':PIN,
         'image_id':os.environ['A_EXECUTION_IMAGE_ID'],'cross_group_consumption':'PENDING_B',
         'pairs':[['C0','C1'],['C1','C2']], 'repair_case':['C0','C0']})


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--repo',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();execute(a.repo.resolve(),a.out.resolve())
