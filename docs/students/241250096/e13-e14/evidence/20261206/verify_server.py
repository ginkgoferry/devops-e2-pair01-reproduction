import hashlib,json,shutil,sys,subprocess,secrets,time
from pathlib import Path
root=Path.cwd();sys.path[:0]=[str(root/'labs/e11e12'),str(root/'labs/e13e14')]
from consumer import verify_handoff,consume
from handoff_a_to_b import make_handoff
from fetch_handoff import fetch
from pipeline import save
out=root/'work/server';summary=json.loads((out/'http-clib/summary.json').read_text());jid=summary['job_id']
result=root/'work/api-jobs'/jid/'evidence/result.json';manifest=json.loads(result.read_text());target=manifest['target_commit']
repo=root/'data/clib-a-integration/repo'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def snapshot(p):return {x.relative_to(p).as_posix():sha(x) for x in p.rglob('*') if x.is_file() and not x.is_symlink()}
before=snapshot(repo);save(out/'source-before.json',before)
record={'measured_source_sha':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'job_id':jid,'trace_id':manifest['trace_id'],'target':target,'image_id':manifest['execution_image_id'],'started_at':time.strftime('%Y-%m-%dT%H:%M:%S%z')}
download=fetch('http://127.0.0.1:8080',jid,target,out/'downloaded-current')
# Bind raw bytes received by HTTP; local result is only the producer manifest.
bundle=out/'downloaded-current';save(bundle/'result.json',json.loads((bundle/'producer-manifest.json').read_text()))
envelope=bundle/'incremental-check.json';digest=sha(envelope)
verify_handoff(repo,target,envelope,digest,bundle)
save(out/'fixed-md.json',make_handoff(bundle/'result.json',target))
rows=[]
def rejected(label,bundle_path,revision,expected):
 p=bundle_path/'incremental-check.json';d=sha(p)
 try:verify_handoff(repo,revision,p,d,bundle_path)
 except ValueError as exc:
  code=getattr(exc,'code','VALUE_ERROR');assert code==expected,(label,code,str(exc))
  rows.append({'case':label,'accepted':False,'error_code':code,'message':str(exc),'cli_exit':1})
 else:raise AssertionError(label+' accepted')
rejected('C2-wrong-target',bundle,'0'*40,'STALE_REPORT')
for label in ('C3-payload-tamper','C3-data-mismatch'):
 dest=out/label;shutil.copytree(bundle,dest)
 if label=='C3-payload-tamper':
  p=dest/'incremental-report.json';original=sha(p);p.write_bytes(p.read_bytes()+b' ')
  detail={'original_sha256':original,'tampered_sha256':sha(p),'kept_original_reference':True}
 else:
  p=dest/'incremental-check.json';e=json.loads(p.read_text());e['data']['findings']=[];save(p,e)
  detail={'envelope_sha256_recomputed':sha(p),'original_payload_sha256':sha(dest/'incremental-report.json')}
 rejected(label,dest,target,'ARTIFACT_HASH_MISMATCH');rows[-1].update(detail)
record['negative_cases']=rows
# Independent repair is a new clone, in the exact producer image.
r=consume(repo,target,envelope,digest,bundle,out/'independent-consume',profile='clib-e3-posix')
assert r['status']=='SUCCEEDED',r
record['independent_consume']={'status':r['status'],'input_sha256':digest,'image_id':r['execution_image_id'],'validation':r['validation']}
after=snapshot(repo);save(out/'source-after.json',after);assert before==after
record['original_source_unchanged']=True;record['original_source_files']=len(before)
# Runtime fake secret only exists in a disposable file, never staged or imaged.
c6=out/'c6';c6.mkdir();p=c6/'injected.log';fake='sk'+'-'+secrets.token_urlsafe(28);p.write_text(fake+'\n');injected=sha(p)
scan=subprocess.run([sys.executable,'labs/e13e14/scan_runtime_logs.py',str(p)],capture_output=True,text=True)
assert scan.returncode==1 and fake not in scan.stdout
p.unlink();(c6/'clean.log').write_text('status=SUCCEEDED cleanup=true\n')
clean=subprocess.run([sys.executable,'labs/e13e14/scan_runtime_logs.py',str(c6)],capture_output=True,text=True);assert clean.returncode==0
record['C6']={'injected_log_sha256':injected,'hit_exit':scan.returncode,'sanitized_hit':scan.stdout,'secret_file_removed':not p.exists(),'clean_exit':clean.returncode,'clean_output':clean.stdout}
# Assert real idempotency: exactly one persisted API job/build, all HTTP contract records passed.
jobs=list((root/'work/api-jobs').glob('job-*/state.json'));assert len(jobs)==1
record['C8']={'persisted_jobs':len(jobs),'same_key_job':jid,'http_checks':summary['checks'],'draft_runs':len(list((root/'work/api-jobs').glob('job-*/evidence/draft-build/result.json')))}
record['artifacts_audited']=0
for ref in manifest['artifacts']:
 name=ref['uri'].split('/',3)[3];p=result.parent/name
 assert sha(p)==ref['sha256'] and p.stat().st_size==ref['bytes'],name
 record['artifacts_audited']+=1
record['recheck']=json.loads((result.parent/'recheck.json').read_text())['data']
record['runtime_records']=json.loads((result.parent/'runtime/execution.json').read_text()) if (result.parent/'runtime/execution.json').exists() else None
record['finished_at']=time.strftime('%Y-%m-%dT%H:%M:%S%z')
save(out/'server-verification.json',record)
print(json.dumps({k:record[k] for k in ('job_id','trace_id','image_id','original_source_unchanged','artifacts_audited','finished_at')},indent=2))
