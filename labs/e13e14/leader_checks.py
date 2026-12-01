"""Leader-only preflight: normal flow, timeout, build failure and new-job recovery."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time
from urllib.parse import urlsplit

from orchestrate import ROOT, execute, host_path
from pipeline import save


def verify_run(folder):
    r = json.loads((folder/'result.json').read_text())
    assert r['status'] == 'SUCCEEDED', r.get('error')
    assert [s['name'] for s in r['stages']] == ['draft', 'full-check', 'incremental-check', 'repair', 'recheck']
    for item in r['artifacts']:
        uri = urlsplit(item['uri'])
        path = (folder/uri.path.lstrip('/')).resolve()
        assert uri.netloc == r['job_id'] and path.is_relative_to(folder.resolve())
        raw = path.read_bytes()
        assert len(raw) == item['bytes'] and hashlib.sha256(raw).hexdigest() == item['sha256']
    envelopes = {}
    for stage in r['stages']:
        name = stage['name'];e = json.loads((folder/(name+'.json')).read_text())
        assert (e['job_id'], e['trace_id'], e['status'], e['execution_image_id']) == (
            r['job_id'], r['trace_id'], 'SUCCEEDED', r['execution_image_id'])
        assert e['commit'] == r['base_commit' if name == 'full-check' else 'target_commit']
        envelopes[name] = e
    reference = envelopes['repair']['data']['input_report']['sha256']
    assert reference == hashlib.sha256((folder/'incremental-check.json').read_bytes()).hexdigest()
    before = envelopes['incremental-check']['data']['findings']
    final = envelopes['recheck']['data']
    assert final['validation']['accepted'] and all(final['validation']['checks'].values())
    assert not any(f['type'] == 'MISSING' for f in final['findings'])
    rd = lambda fs: {(f['target'], f['dependency']) for f in fs if f['type'] == 'REDUNDANT'}
    assert rd(before) == rd(final['findings'])
    executions = json.loads((folder/'runtime/executions.json').read_text())['executions']
    assert executions and all(e['actual_image_id'] == r['execution_image_id']
        and e['network_mode'] == 'none' and e['exit_code'] == 0 and e['removed'] for e in executions)
    roles = {x['role'] for x in json.loads((folder/'http-records.json').read_text())}
    assert roles == {'draft', 'buildchecker', 'echecker', 'mdfixer'}
    return {'status':'PASS','job_id':r['job_id'],'trace_id':r['trace_id'],
        'execution_image_id':r['execution_image_id'],'artifact_count':len(r['artifacts']),
        'worker_executions':len(executions),'target_md_before':sum(f['type']=='MISSING' for f in before),
        'target_md_after':0,'rd_after':len(rd(final['findings'])),
        'other_target_missing':final.get('other_target_missing',0)}


def no_leftovers(folder):
    processes = subprocess.check_output(['ps','-eo','pid,args'], text=True)
    matching = [line for line in processes.splitlines() if 'docker build' in line and folder.name in line]
    running = subprocess.check_output(['docker','ps','--filter',
        'label=e11e12.owner=/course/'+folder.relative_to(ROOT).as_posix()+'/runtime','--format','{{.ID}}'],text=True).strip()
    save(folder/'cleanup-observation.json', {'matching_build_clients':matching,'running_workers':running,
         'scope':'post-run observation of this isolated job only'})
    assert not matching and not running


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--request',type=Path,required=True)
    p.add_argument('--out',type=Path,required=True)
    p.add_argument('--scope',choices=['sample','clib-self-preflight'],required=True)
    a = p.parse_args();out=a.out.resolve()
    if out.exists() or not out.is_relative_to((ROOT/'work').resolve()):
        p.error('Use a fresh work directory')
    out.mkdir(parents=True)
    request=json.loads(a.request.read_text())
    input_repo=Path(host_path(request['repo']))
    before=subprocess.check_output(['git','-C',str(input_repo),'rev-parse','HEAD'],text=True).strip()
    source_files={name:hashlib.sha256((input_repo/name).read_bytes()).hexdigest()
        for name in subprocess.check_output(['git','-C',str(input_repo),'ls-files','-z']).decode().split('\0') if name}
    results=[]
    for name,changes in [('normal',{}),('timeout',{'build_timeout':0.01}),('build-failure',{}),('recovery',{})]:
        req=dict(request,**changes)
        if name=='build-failure':
            candidate=Path(host_path(req['candidate']));text=candidate.read_text()
            bad=ROOT/'data'/('leader-fault-'+out.name)/'candidate.Dockerfile'
            bad.parent.mkdir(parents=True,exist_ok=False)
            # An actual failed Docker build, never an error-string oracle.
            lines=text.splitlines()
            bad.write_text(lines[0]+'\nRUN exit 42\n'+'\n'.join(lines[1:])+'\n')
            req['candidate']=str(bad)
        started=time.time();folder=out/name
        r=execute(req,folder)
        if name in ('normal','recovery'):
            result=verify_run(folder)
        else:
            assert r['status'] in ('FAILED','TIMED_OUT'), r
            draft=json.loads((folder/'draft-build/result.json').read_text())
            assert draft['status']=='TIMED_OUT' if name=='timeout' else draft['status']=='FAILED'
            result={'status':'EXPECTED_REJECTION','job_id':r['job_id'],'trace_id':r['trace_id'],
                    'error':r.get('error'),'draft_status':draft['status']}
        no_leftovers(folder)
        result.update(case=name,started_epoch=started,finished_epoch=time.time());results.append(result)
        save(out/'progress.json',results)
        print(name,result['status'],flush=True)
    assert len({r['job_id'] for r in results})==4 and len({r['trace_id'] for r in results})==4
    for name,digest in source_files.items():assert hashlib.sha256((input_repo/name).read_bytes()).hexdigest()==digest
    assert subprocess.check_output(['git','-C',str(input_repo),'rev-parse','HEAD'],text=True).strip()==before
    summary={'status':'LEADER_PREFLIGHT_PASS_NOT_E13_EXIT','scope':a.scope,
        'source_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'cases':results,'original_tracked_files_unchanged':len(source_files),
        'partner_signoff':False,'teacher_hidden_tests':'PENDING','release':'PENDING'}
    save(out/'summary.json',summary)
    print(json.dumps(summary),flush=True)


if __name__=='__main__':
    main()
