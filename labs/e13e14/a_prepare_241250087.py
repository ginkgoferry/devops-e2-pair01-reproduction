"""Student-owned E13 exchange project derived from, and distinct from, fixture."""
import json,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2];sys.path.insert(0,str(ROOT/'labs/e8e10'))
from lab import fixture,commit,run,save

def prepare():
    out=ROOT/'data/a-e13-project-v2';p=out/'repo'
    if out.exists():raise ValueError('Use the preserved project; never overwrite input history')
    fixture(p);run(['git','config','user.name','241250087'],p);run(['git','config','user.email','241250087@localhost'],p)
    (p/'include').mkdir();(p/'include/a_feature.h').write_text('#define A_FEATURE 0\n');(p/'include/a_leaf.h').write_text('#define A_LEAF 0\n')
    f=p/'main.c';f.write_text('#include "include/a_feature.h"\n'+f.read_text().replace('VALUE+helper()','VALUE+helper()+A_FEATURE'))
    base='docker.m.daocloud.io/library/python:3.13-slim'
    broken=f'FROM {base}\nWORKDIR /work\nCOPY . ./\nRUN make app\nCMD ["./app"]\n'
    (p/'Dockerfile.broken').write_text(broken)
    c0=commit(p,'A E13 C0: nested feature header and equivalent output')
    (p/'include/a_feature.h').write_text('#include "a_leaf.h"\n#define A_FEATURE A_LEAF\n')
    c1=commit(p,'A E13 C1: existing nested header introduces leaf dependency')
    run(['git','bundle','create',str(out/'history.bundle'),'--all'],p)
    base='docker.m.daocloud.io/library/python:3.13-slim'
    broken=f'FROM {base}\nWORKDIR /work\nCOPY . ./\nRUN make app\nCMD ["./app"]\n'
    candidate=broken.replace(base,base+'@sha256:f82c96458eedc847b233e582eb31336f4954b39cae020b6dcf5b3ed0e5cbcd74',1).replace('RUN make app','RUN apt-get update && apt-get install -y --no-install-recommends gcc make git strace libc6-dev && rm -rf /var/lib/apt/lists/*\nRUN make app')
    candidate=candidate.replace('RUN apt-get update',"RUN sed -i 's|http://deb.debian.org|https://mirrors.tuna.tsinghua.edu.cn|g' /etc/apt/sources.list.d/debian.sources && apt-get update")
    (out/'Dockerfile.broken').write_text(broken);(out/'candidate.Dockerfile').write_text(candidate)
    # Baseline/target stay the source-only C0/C1; stage Dockerfile fault separately.
    for name,sha in [('C0',c0),('C1',c1)]:
        save(out/(name+'.json'),dict(mode='e12',repo='/course/data/a-e13-project-v2/repo',base=c0,target=sha,
            candidate='/course/data/a-e13-project-v2/candidate.Dockerfile',expected_output='1',build_timeout=600))
    save(out/'project.json',dict(provider='241250087',source='course fixture plus A-owned committed nested-header changes',
        course_repository='https://github.com/ginkgoferry/devops-e2-pair01-reproduction',C0=c0,C1=c1,
        expected_output='1; config.h VALUE=2 must produce2',configuration='GCC -O0 explicit Make',
        expected_C1_MD=['config.h','include/a_feature.h','include/a_leaf.h'],expected_RD=['unused.h'],
        partner_confirmation='PENDING',compose_project='e14-a241250087',ports=[58081,58082,58083,58084]))
    print(json.dumps(dict(C0=c0,C1=c1)))

if __name__=='__main__':prepare()
