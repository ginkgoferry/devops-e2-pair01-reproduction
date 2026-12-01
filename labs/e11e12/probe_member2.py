"""Real HTTP evidence collector; never substitutes a mocked pipeline for E12."""
import argparse
import hashlib
import json
from pathlib import Path
import time
from urllib.request import Request,urlopen
from urllib.error import HTTPError


def probe(url, request, out):
    out=Path(out)
    if out.exists():raise ValueError('OUTPUT_EXISTS')
    out.mkdir(parents=True);records=[]
    def call(label,method,path,body=None,expected=200):
        data=json.dumps(body).encode() if body is not None else None
        (out/(label+'-request.json')).write_text(json.dumps({'method':method,'url':url+path,'body':body},ensure_ascii=False,indent=2))
        req=Request(url+path,data=data,method=method,headers={'Content-Type':'application/json'})
        try:r=urlopen(req,timeout=30)
        except HTTPError as ex:r=ex
        with r:raw=r.read();status=r.code;headers=dict(r.headers)
        (out/(label+'-body')).write_bytes(raw)
        (out/(label+'-response.json')).write_text(json.dumps({'status':status,'headers':headers},indent=2))
        records.append({'label':label,'status':status,'expected':expected})
        assert status==expected,(label,status,raw)
        return raw,headers
    call('health','GET','/health')
    body={'idempotency_key':'member2-'+out.name,'input':json.loads(Path(request).read_text())}
    raw,_=call('submit','POST','/v1/jobs',body,202);jid=json.loads(raw)['job_id'];path='/v1/jobs/'+jid
    raw,_=call('same-key','POST','/v1/jobs',body,202);assert json.loads(raw)['job_id']==jid
    changed=json.loads(json.dumps(body));changed['input']['expected_output']='99'
    call('conflict','POST','/v1/jobs',changed,409)
    call('invalid','POST','/v1/jobs',[],400)
    call('unknown','GET','/v1/jobs/job-does-not-exist',expected=404)
    call('not-ready','GET',path+'/artifacts',expected=409)
    for i in range(900):
        raw,_=call('poll-%03d'%i,'GET',path);state=json.loads(raw)
        if state['status'] in ('SUCCEEDED','FAILED','TIMED_OUT'):break
        time.sleep(1)
    assert state['status']=='SUCCEEDED',state
    raw,_=call('artifacts','GET',path+'/artifacts');manifest=json.loads(raw)
    assert [s['name'] for s in manifest['stages']]==['draft','full-check','incremental-check','repair','recheck']
    for name in ('candidate.patch','incremental-check.json','incremental-report.json','repair.json','recheck.json','draft.json','full-check.json','target-full/findings.json'):
        raw,headers=call('download-'+name.replace('/','-'),'GET',path+'/files/'+name)
        ref=next(a for a in manifest['artifacts'] if a['uri']=='artifact://'+jid+'/'+name)
        normalized_headers={key.lower():value for key,value in headers.items()}
        digest=hashlib.sha256(raw).hexdigest();assert digest==ref['sha256']==normalized_headers['x-content-sha256']
        dest=out/'bundle'/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
    for label,name in (('traversal','%2e%2e/state.json'),('git-path','target-project/.git/config'),('missing-file','missing')):
        call(label,'GET',path+'/files/'+name,expected=404)
    final=json.loads((out/'bundle/recheck.json').read_text())
    assert final['data']['validation']['accepted']
    assert not any(f['type']=='MISSING' for f in final['data']['findings'])
    assert any(f['type']=='REDUNDANT' for f in final['data']['findings'])
    summary={'job_id':jid,'trace_id':manifest['trace_id'],'status':state['status'],'checks':records,'input':body}
    (out/'summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n');print(json.dumps(summary))

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--url',default='http://127.0.0.1:8083');a.add_argument('--request',required=True);a.add_argument('--out',required=True);probe(**vars(a.parse_args()))
