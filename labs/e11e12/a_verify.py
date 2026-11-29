"""A-only sample integration and real HTTP contract exercise; never repairs."""
import argparse,hashlib,json,subprocess,sys,time
from pathlib import Path
import urllib.request,urllib.error
from lab import fixture,scan,save,commit,run
from pipeline import execute,check_envelope,load_artifact,Failure


def main(stage,out):
    out.mkdir(parents=True,exist_ok=False)
    if stage=='tests':
        for folder in ['labs/e8e10','labs/e11e12']:
            subprocess.run([sys.executable,'-m','unittest','discover','-s',folder,'-p','test_*.py','-v'],check=True)
        return
    repo=Path('/course/data/a-241250087-'+out.parent.name)
    fixture(repo);base=run(['git','rev-parse','HEAD'],repo).strip()
    (repo/'main.c').write_text('#include "extra.h"\n'+(repo/'main.c').read_text());target=commit(repo,'A E11 include change')
    request=dict(mode='e11-a',repo=str(repo),base=base,target=target)
    save(out/'request-input.json',request)
    if stage=='e11':
        result=execute(request,out/'include');assert result['status']=='SUCCEEDED',result
        (repo/'helper.c').write_text('int helper(void){return 0+0;}\n');body=commit(repo,'A independent body change')
        result=execute(dict(request,base=target,target=body),out/'body');assert result['status']=='SUCCEEDED',result
        report=json.loads((out/'body/incremental-report.json').read_text());assert len(report['reused'])==2
        check_envelope(json.loads((out/'include/incremental-check.json').read_text()),target,'incremental-check')
        save(out/'result.json',{'status':'SUCCEEDED','include':target,'body':body,'body_reused':report['reused']})
    else:
        proc=subprocess.Popen([sys.executable,'labs/e11e12/server.py','--host','127.0.0.1','--port','18087'])
        records=[]
        def http(path,data=None):
            req=urllib.request.Request('http://127.0.0.1:18087'+path,data=None if data is None else json.dumps(data).encode(),headers={'Content-Type':'application/json'})
            try:
                with urllib.request.urlopen(req,timeout=30) as r:body=r.read();code=r.status;headers=dict(r.headers)
            except urllib.error.HTTPError as r:body=r.read();code=r.code;headers=dict(r.headers)
            records.append({'path':path,'request':data,'status':code,'headers':headers,'body':body.decode()})
            return code,body,headers
        try:
            for _ in range(50):
                try:http('/health');break
                except OSError:time.sleep(.1)
            body=dict(idempotency_key='a-'+out.parent.name,input=request)
            code,data,_=http('/v1/jobs',body);assert code==202;jid=json.loads(data)['job_id']
            assert json.loads(http('/v1/jobs',body)[1])['job_id']==jid
            conflict=dict(body,input=dict(request,target=base));assert http('/v1/jobs',conflict)[0]==409
            for _ in range(300):
                state=json.loads(http('/v1/jobs/'+jid)[1])
                if state['status'] in ['SUCCEEDED','FAILED','TIMED_OUT']:break
                time.sleep(.2)
            assert state['status']=='SUCCEEDED',state
            result=json.loads(http('/v1/jobs/'+jid+'/artifacts')[1]);save(out/'api-result.json',result)
            reference=next(s['artifact'] for s in result['stages'] if s['name']=='incremental-check')
            code,data,headers=http('/v1/jobs/'+jid+'/files/incremental-check.json')
            digest=hashlib.sha256(data).hexdigest();assert digest==reference['sha256']==headers['X-Content-SHA256']
            (out/'downloaded-incremental-check.json').write_bytes(data)
            report=json.loads(data);check_envelope(report,target,'incremental-check')
            stale=dict(report,commit=base)
            try:check_envelope(stale,target,'incremental-check');raise AssertionError('stale accepted')
            except Failure as ex:assert ex.code=='STALE_REPORT'
            save(out/'result.json',dict(status='SUCCEEDED',job_id=jid,trace_id=result['trace_id'],sha256=digest,
                 scope='A-only HTTP integration; cross-machine B consumption pending'))
        finally:
            proc.terminate();proc.wait(timeout=10);save(out/'http-records.json',records)
    run(['git','bundle','create',str(out/'history.bundle'),'--all'],repo)


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['tests','e11','api']);p.add_argument('--out',type=Path,required=True);a=p.parse_args();main(a.stage,a.out.resolve())
