"""B-only adapter for the original clib E3 project; no A detection implementation."""
import difflib
import re
import shutil
import subprocess
import time
from pathlib import Path
from lab import run, save, commit

TARGET='clib-configure'


def clone(repo, target, dest, logs):
    logs.mkdir(parents=True,exist_ok=True)
    for name,argv,cwd in (
        ('clone',['git','clone','--no-hardlinks','--no-checkout',str(repo),str(dest)],repo),
        ('checkout',['git','checkout','--detach',target],dest)):
        p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True,timeout=120)
        (logs/(name+'.log')).write_text(p.stdout+p.stderr)
        if p.returncode:raise ValueError('CLIB_SNAPSHOT_FAILED '+name)
    if not (dest/'src/common/clib-settings.c').is_file() or not (dest/'src/version.h').is_file():
        raise ValueError('UNSUPPORTED_PROJECT')


def patch(project, report):
    if report['commit']!=run(['git','rev-parse','HEAD'],project).strip():raise ValueError('STALE_REPORT')
    original=(project/'Makefile').read_text();changed=original;edits=[]
    rule=re.search(r'^\$\(BINS\):([^\n]*)$',changed,re.M)
    if not rule:raise ValueError('UNSUPPORTED_RULE clib BINS')
    additions=[]
    for f in report['findings']:
        if f['type']!='MISSING':continue
        if f['target']!=TARGET:raise ValueError('UNSUPPORTED_TARGET '+f['target'])
        dep=f['dependency']
        if not re.fullmatch(r'[\w./-]+',dep) or Path(dep).is_absolute() or '..' in Path(dep).parts or not (project/dep).resolve().is_relative_to(project.resolve()):raise ValueError('UNSAFE_PATH')
        if not (project/dep).is_file():raise ValueError('MISSING_INPUT '+dep)
        # Use the original upstream macro for common sources, retaining its shared scope.
        value='$(COMMON_SRC)' if dep.startswith('src/common/') and dep.endswith('.c') else dep
        if value not in rule[1].split() and value not in additions:
            additions.append(value)
            edits.append({'target':TARGET,'dependency':dep,'declaration':'$(BINS)','addition':value,'style':'macro','scope':'all BINS, as in original shared upstream rule'})
    if additions:
        declaration=rule.group(0)
        if '$(COMMON_SRC)' in additions:
            if '$(SRC)' not in rule[1].split():raise ValueError('UNSUPPORTED_RULE clib SRC')
            declaration=declaration.replace('$(SRC)','$(SRC) $(COMMON_SRC)',1)
            additions.remove('$(COMMON_SRC)')
        if additions:declaration+=' '+' '.join(additions)
        changed=changed[:rule.start()]+declaration+changed[rule.end():]
    return ''.join(difflib.unified_diff(original.splitlines(True),changed.splitlines(True),fromfile='a/Makefile',tofile='b/Makefile')),edits


def full(project, out):
    from buildchecker.fullcheck import full_check
    preparation=Path(__file__).resolve().with_name('clib_recheck_prepare.py')
    result=full_check(project,out,clean_command='python3 '+str(preparation),build_command='make clib-configure',timeout=180)
    if result['status']!='SUCCEEDED':raise ValueError('CLIB_RECHECK_FAILED '+str(result.get('error')))
    result['findings']=[f for f in result['findings'] if f['target']==TARGET]
    result['configured_target']=TARGET
    result['recheck_scope']='clib-configure target recipe, original prerequisite objects prebuilt; not an A full clean-build graph'
    save(out/'target-findings.json',result)
    return result


def validate(project, patchfile, evidence):
    evidence.mkdir(parents=True);before=(project/'Makefile').read_bytes()
    sandbox=evidence/'sandbox'
    shutil.copytree(project,sandbox,ignore=shutil.ignore_patterns('.git','*.o','*.d','clib-configure'))
    run(['git','init','-b','main'],sandbox);run(['git','config','user.name','ClibValidation'],sandbox);run(['git','config','user.email','fixture@localhost'],sandbox);commit(sandbox,'clib sandbox input')
    checks={};error=None
    def command(argv,cwd,label,expected=0):
        p=subprocess.run(argv,cwd=cwd,capture_output=True,text=True,timeout=180)
        (evidence/(label+'.log')).write_text(p.stdout+p.stderr)
        if p.returncode!=expected:raise ValueError(label+' exit '+str(p.returncode))
        return p.stdout+p.stderr
    try:
        command(['git','apply','--check',str(patchfile.resolve())],sandbox,'apply-check');command(['git','apply',str(patchfile.resolve())],sandbox,'apply');checks['patch_applies']=True
        command(['make','clean'],sandbox,'clean');command(['make',TARGET],sandbox,'build');checks['build']=True
        probe=evidence/'probe';probe.mkdir();(probe/'clib.json').write_text('{"name":"probe","version":"1.0.0"}')
        checks['test']='configured 0 packages' in command([str(sandbox/TARGET)],probe,'manifest-before')
        settings=sandbox/'src/common/clib-settings.c';old=settings.read_text()
        if '{"clib.json", "package.json", 0}' not in old:raise ValueError('UNSUPPORTED_SOURCE_PROBE')
        time.sleep(1.05);settings.write_text(old.replace('{"clib.json", "package.json", 0}','{"custom-manifest.json", 0}'))
        command(['make',TARGET],sandbox,'source-incremental')
        p=subprocess.run([str(sandbox/TARGET)],cwd=probe,capture_output=True,text=True,timeout=30)
        (evidence/'manifest-after.log').write_text(p.stdout+p.stderr)
        checks['source_change']=p.returncode==244
        header=sandbox/'src/version.h';old=header.read_text()
        if not re.search(r'#define CLIB_VERSION "[^"]+"',old):raise ValueError('UNSUPPORTED_HEADER_PROBE')
        time.sleep(1.05);header.write_text(re.sub(r'#define CLIB_VERSION "[^"]+"','#define CLIB_VERSION "9.9.2"',old))
        command(['make',TARGET],sandbox,'header-incremental')
        checks['header_change']=command([str(sandbox/TARGET),'--version'],sandbox,'version-after').strip()=='9.9.2'
        recheck=full(sandbox,evidence/'dynamic-recheck')
        checks['no_missing']=not any(f['type']=='MISSING' for f in recheck['findings'])
    except (ValueError,OSError,subprocess.SubprocessError) as ex:error=str(ex)
    accepted=set(checks)=={'patch_applies','build','test','source_change','header_change','no_missing'} and all(checks.values()) and error is None
    if accepted:(project/'Makefile').write_bytes((sandbox/'Makefile').read_bytes())
    unchanged=(project/'Makefile').read_bytes()==before
    result={'accepted':accepted,'checks':checks,'error':error,'source_unchanged':unchanged,'rollback':not accepted and unchanged,'profile':'clib-e3-posix','target':TARGET}
    save(evidence/'validation.json',result);return result
