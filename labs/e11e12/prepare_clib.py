"""Reuse the E3 real project and verify C0/C1/C2 without inventing new commits."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
from pipeline import ROOT, Failure, save


def git(repo, *args):
    return subprocess.check_output(['git', *args], cwd=repo, text=True, stderr=subprocess.STDOUT).strip()


def prepare(source, out):
    source, out = Path(source).resolve(), Path(out).resolve()
    if out.exists():raise Failure('OUTPUT_EXISTS', 'Use a fresh project directory')
    config=json.loads((ROOT/'labs/e11e12/projects/clib.json').read_text())
    pin=json.loads((ROOT/config['source_manifest']).read_text())
    for name, sha in config['commits'].items():
        if pin['commits'][name]['hash'] != sha or git(source,'rev-parse','--verify',sha+'^{commit}') != sha:
            raise Failure('STALE_REPORT', 'Original clib version mismatch: '+name)
    for a,b in (('C0','C1'),('C1','C2')):
        subprocess.run(['git','merge-base','--is-ancestor',config['commits'][a],config['commits'][b]],cwd=source,check=True)
    # Verify original input bytes before creating any new workspace.
    for name, entry in pin['fixed_artifacts'].items():
        raw=subprocess.check_output(['git','show',config['commits']['C0']+':'+name],cwd=source)
        if hashlib.sha256(raw).hexdigest()!=entry['sha256']:
            raise Failure('ARTIFACT_HASH_MISMATCH',name)
    out.mkdir(parents=True)
    repo=out/'repo'
    subprocess.run(['git','clone','--no-hardlinks','--no-checkout',str(source),str(repo)],check=True,capture_output=True)
    git(repo,'checkout','--detach',config['commits']['C0'])
    records=[]
    for name,sha in config['commits'].items():
        records.append({'label':name,'sha':sha,'subject':git(repo,'show','-s','--format=%s',sha),
                        'makefile_sha256':hashlib.sha256(subprocess.check_output(['git','show',sha+':Makefile'],cwd=repo)).hexdigest()})
    for a,b in (('C0','C1'),('C1','C2')):
        (out/(a+'-'+b+'.diff')).write_text(git(repo,'diff',config['commits'][a],config['commits'][b])+'\n')
    subprocess.run(['git','bundle','create',str(out/'clib-history.bundle'),'--all'],cwd=repo,check=True,capture_output=True)
    config['verified_commits']=records
    config['local_source']=str(source)
    config['origin']=git(source,'remote','get-url','origin')
    config['status']='PREPARED'
    config['formal_a_handoff']='PENDING'
    save(out/'project.json',config)
    print(json.dumps({'status':'PREPARED','out':str(out),'commits':records},ensure_ascii=False))
    return config


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',type=Path,required=True);p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();prepare(a.source,a.out)

if __name__=='__main__':main()
