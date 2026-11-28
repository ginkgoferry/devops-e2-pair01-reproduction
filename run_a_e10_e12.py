"""A-track cloud execution with immutable image, clean source and raw logs."""
import argparse
from datetime import datetime,timezone
import hashlib,json,os,subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parent


def main():
    p=argparse.ArgumentParser();p.add_argument('stage',choices=['tests','e10','e11','clib','api'])
    p.add_argument('--out',required=True);p.add_argument('--image',default='course-a-e10e12:241250087');a=p.parse_args()
    def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT,text=True).strip()
    if os.name!='posix' or git('status','--porcelain'):p.error('Linux and clean committed source required')
    out=(ROOT/a.out).resolve()
    if not out.is_relative_to(ROOT/'work') or out==ROOT/'work':p.error('New work subdirectory required')
    out.mkdir(parents=True,exist_ok=False)
    image=json.loads(subprocess.check_output(['docker','image','inspect',a.image]))[0]
    meta=dict(source_sha=git('rev-parse','HEAD'),student=git('config','--local','user.name'),
              image_id=image['Id'],stage=a.stage,utc=datetime.now(timezone.utc).isoformat(),
              host_os=Path('/etc/os-release').read_text(),memory=Path('/proc/meminfo').read_text().splitlines()[0])
    (out/'invocation.json').write_text(json.dumps(meta,indent=2))
    relative='/course/'+out.relative_to(ROOT).as_posix()
    cmd=['docker','run','--rm','--network','none','--cap-add','SYS_PTRACE','--cpus','2','--memory','1g','--pids-limit','256',
         '-e','HOME=/tmp','-e','PYTHONDONTWRITEBYTECODE=1','-e','A_EXECUTION_IMAGE_ID='+image['Id'],
         '-e','PYTHONPATH=/course/labs/e11e12:/course/labs/e8e10:/app',
         '--mount',f'type=bind,src={ROOT},dst=/course,readonly',
         '--mount',f'type=bind,src={ROOT / "work"},dst=/course/work',
         '--mount',f'type=bind,src={ROOT / "data"},dst=/course/data',
         '-w','/course',image['Id'],'python3']
    if a.stage=='tests':cmd+=['labs/e11e12/a_verify.py','tests','--out',relative+'/evidence']
    elif a.stage=='e10':cmd+=['labs/e11e12/a_e10.py','--out',relative+'/evidence']
    elif a.stage=='clib':cmd+=['labs/e11e12/a_clib.py','--repo','/course/data/clib','--out',relative+'/evidence']
    else:cmd+=['labs/e11e12/a_verify.py',a.stage,'--out',relative+'/evidence']
    (out/'command.json').write_text(json.dumps(cmd,indent=2))
    with (out/'stdout.log').open('wb') as stdout,(out/'stderr.log').open('wb') as stderr:
        result=subprocess.run(cmd,stdout=stdout,stderr=stderr,timeout=1800)
    (out/'exit-code.json').write_text(json.dumps({'exit_code':result.returncode}))
    (out/'sha256.json').write_text(json.dumps({x.relative_to(out).as_posix():hashlib.sha256(x.read_bytes()).hexdigest()
        for x in sorted(out.rglob('*')) if x.is_file() and '.git' not in x.parts},indent=2))
    print(a.stage,'EXIT',result.returncode,'OUT',out)
    return result.returncode


if __name__=='__main__':raise SystemExit(main())
