"""A executes current partner inputs; incomplete external gates stay pending."""
import hashlib,json,os,subprocess,sys,time,threading,urllib.request,urllib.error
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path[:0]=[str(ROOT/'labs/e11e12'),str(ROOT/'labs/e13e14')]
from pipeline import execute,save,Failure
from consumer import verify_handoff
from image_runtime import ImageRuntime
from clib_consumer import patch
from leader_checks import no_leftovers
import server

def main():
    out=ROOT/'work/a-e13-cross-01';out.mkdir(exist_ok=False)
    image=json.loads(subprocess.check_output(['docker','image','inspect','course-e13e14:241250087']))[0]['Id']
    os.environ['E11E12_HOST_ROOT']=str(ROOT)
    repo=ROOT/'data/clib-integration/repo';c0='29b81162e796c6efa45d2ad42db8b191a04f771f'
    request=dict(mode='e11-a',profile='clib-e3-posix',repo=str(repo),base=c0,target=c0,execution_image_id=image)
    rows={};r=execute(request,out/'C1-A-current')
    assert r['status']=='SUCCEEDED',r.get('error')
    rows['C1']=dict(a_full_incremental='PASS',b_consumption_and_partner_signoff='PENDING',job=r['job_id'],trace=r['trace_id'])
    report=out/'C1-A-current/incremental-check.json';digest=hashlib.sha256(report.read_bytes()).hexdigest()
    for case,target,data,expected in [('C2','2e8f12fe76f21fb5f0fb09338f06743a17a7592e',report.read_bytes(),'STALE_REPORT'),('C3',c0,report.read_bytes()+b'\n','ARTIFACT_HASH_MISMATCH')]:
        p=out/(case+'.json');p.write_bytes(data)
        try:verify_handoff(repo,target,p,digest,report.parent);raise AssertionError('Accepted bad report')
        except Failure as ex:assert ex.code==expected;rows[case]=dict(status='PASS',error=ex.code,original_sha=digest,actual_sha=hashlib.sha256(data).hexdigest())
    from orchestrate import execute as four
    timeout=json.loads((ROOT/'data/clib-integration/e12-c0-repair.json').read_text());timeout['build_timeout']=0.01
    timed=four(timeout,out/'C4-timeout');draft=json.loads((out/'C4-timeout/draft-build/result.json').read_text())
    assert timed['status'] in ('FAILED','TIMED_OUT') and draft['status']=='TIMED_OUT';no_leftovers(out/'C4-timeout')
    rows['C4']=dict(status='PASS',outer=timed['status'],inner=draft['status'],job=timed['job_id'])
    p=out/'C5-project';subprocess.run(['git','clone','--no-hardlinks',str(repo),str(p)],check=True,capture_output=True)
    before=(p/'Makefile').read_bytes();oldhead=subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()
    envelope=json.loads(report.read_text());payload=envelope['data'];missing=[f for f in payload['findings'] if f['type']=='MISSING' and f['dependency']=='src/common/clib-settings.c']
    diff,edits=patch(p,dict(payload,findings=missing));patchfile=out/'C5-incomplete.patch';patchfile.write_text(diff)
    runtime=ImageRuntime(image,out/'C5-runtime');verdict=runtime.run('clib-validate',dict(project=str(p),patch=str(patchfile),out=str(out/'C5-validation')))
    assert not verdict['accepted'] and verdict['rollback'] and verdict['source_unchanged'] and (p/'Makefile').read_bytes()==before
    assert subprocess.check_output(['git','-C',str(repo),'rev-parse','HEAD']).decode().strip()==oldhead
    rows['C5']=dict(status='PASS',validation=verdict,original_head=oldhead)
    probe=out/'C6-probe.log';probe.write_text('api_key = '+repr('sk-'+('demo'*8))+'\n')
    scanner=ROOT/'labs/e13e14/scan_runtime_logs.py';codes=[]
    for name in ['hit','clean']:
        if name=='clean':probe.write_text('clean probe completed\n')
        with (out/('C6-'+name+'.txt')).open('w') as f:code=subprocess.run([sys.executable,str(scanner),str(probe)],stdout=f).returncode
        codes.append(code)
    assert codes==[1,0];rows['C6']=dict(status='PASS',scan_exit_codes=codes)
    bad=execute(dict(request,base='0'*40),out/'C7-failed');good=execute(request,out/'C7-good')
    assert bad['status']=='FAILED' and good['status']=='SUCCEEDED' and bad['job_id']!=good['job_id'] and bad['trace_id']!=good['trace_id']
    rows['C7']=dict(status='PASS',failed_job=bad['job_id'],good_job=good['job_id'])
    store=server.Store(out/'C8-jobs');httpd=server.create_server('127.0.0.1',0,store);threading.Thread(target=httpd.serve_forever,daemon=True).start()
    records=[]
    def post(data):
        req=urllib.request.Request('http://127.0.0.1:'+str(httpd.server_port)+'/v1/jobs',data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
        try:resp=urllib.request.urlopen(req,timeout=30)
        except urllib.error.HTTPError as ex:resp=ex
        with resp:raw=resp.read();code=resp.status
        records.append(dict(request=data,status=code,body=json.loads(raw)));return code,json.loads(raw)
    body=dict(idempotency_key='a-e13-c8',input=request)
    try:
        a,one=post(body);b,two=post(body);c,conflict=post(dict(body,input=dict(request,target='2e8f12fe76f21fb5f0fb09338f06743a17a7592e')))
        assert a==b==202 and one['job_id']==two['job_id'] and c==409
        while store.jobs[one['job_id']]['status'] in ('QUEUED','RUNNING'):time.sleep(1)
        assert store.jobs[one['job_id']]['status']=='SUCCEEDED'
        rows['C8']=dict(status='PASS',job=one['job_id'],responses=records)
    finally:httpd.shutdown();httpd.server_close();store.pool.shutdown()
    save(out/'matrix.json',dict(cases=rows,teacher_hidden_tests='PENDING',partner_signoff=False,e13_gate='PENDING',rc='NOT_CREATED',image_id=image))
    print(json.dumps(rows))

if __name__=='__main__':main()
