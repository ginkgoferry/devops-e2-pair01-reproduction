import json
import hashlib
from pathlib import Path
from pipeline import ROOT, save
from lab import fixture,commit,scan

def main():
    root=ROOT/'data/integration-sample'
    if root.exists():raise SystemExit('data/integration-sample already exists; preserve it and choose a new workspace')
    project=root/'repo';fixture(project)
    broken='FROM python:3.13-slim\nWORKDIR /work\nCOPY main.c helper.c config.h extra.h unused.h Makefile ./\nRUN make app\nCMD ["./app"]\n'
    (project/'Dockerfile.broken').write_text(broken,encoding='utf-8')
    base=commit(project,'integration C0')
    (project/'main.c').write_text('#include "extra.h"\n'+(project/'main.c').read_text(),encoding='utf-8')
    target=commit(project,'integration C1 add project include')
    pin='FROM python:3.13-slim@sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f'
    candidate=broken.replace('FROM python:3.13-slim',pin).replace('RUN make app','RUN apt-get update && apt-get install -y --no-install-recommends build-essential git strace && rm -rf /var/lib/apt/lists/*\nRUN make app')
    (root/'candidate.Dockerfile').write_text(candidate,encoding='utf-8')
    fixed=scan(project)
    fixed_path=root/'fixed-md.json'
    save(fixed_path,{'schema_version':'e11e12-1','kind':'fixed-md','status':'SUCCEEDED','commit':target,
         'data':fixed,'source_report':{'job_id':'controlled-sample-a','trace_id':'controlled-sample-a',
         'uri':'artifact://controlled-sample-a/incremental-check.json',
         'sha256':hashlib.sha256(json.dumps(fixed,sort_keys=True).encode()).hexdigest()},
         'source':'CONTROLLED_SAMPLE_NOT_A_GROUP_REPORT'})
    for mode in ('e11-a','e11-b','e12'):
        request={'mode':mode,'repo':str(project),'base':base,'target':target,'candidate':str(root/'candidate.Dockerfile'),'fixed_report':str(fixed_path),'expected_output':'1','build_timeout':600}
        if mode=='e11-b':request['fixed_report_sha256']=hashlib.sha256(fixed_path.read_bytes()).hexdigest()
        save(root/(mode+'.json'),request)
    save(root/'dataset.json',{'source':'course-generated controlled C/Make project','base_commit':base,'target_commit':target,'candidate_source':'recorded dependency-install pattern adapted to the two-source-file project; leader explicitly added git/strace for same-image detection, no new model call','expected_output':'1','runtime_tools':['gcc','make','git','strace'],'purpose':'classroom baseline; replace request paths with your own project for real-data integration'})
    print(root)

if __name__=='__main__':main()
