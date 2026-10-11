#!/usr/bin/env python3
"""E3 A-group reproducible instructor-derived fixtures; not a detector."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent

def save(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + '\n')

def write(path, text):
    path.write_text(text)

parser = argparse.ArgumentParser()
parser.add_argument('--strace', default=shutil.which('strace'))
args = parser.parse_args()
stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
E = ROOT / 'evidence' / stamp
E.mkdir(parents=True)
W = Path(tempfile.mkdtemp(prefix='e3-a-'))
commands, checks = [], []
env = dict(os.environ, LC_ALL='C', TZ='UTC')

def run(cmd, cwd=W, allowed=(0,)):
    n = len(commands) + 1
    start = time.monotonic()
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True)
    item = {'id': n, 'argv': cmd, 'cwd': str(cwd), 'exit_code': p.returncode,
            'stdout': p.stdout, 'stderr': p.stderr, 'elapsed_seconds': time.monotonic()-start}
    commands.append(item)
    write(E / f'{n:02d}.log', '$ ' + ' '.join(cmd) + '\n' + p.stdout + p.stderr + f'\nEXIT={p.returncode}\n')
    save(E / 'commands.json', commands)
    if p.returncode not in allowed:
        raise RuntimeError(f'Command {n} failed: {cmd}; see {E}')
    return p.stdout.strip()

def check(name, actual, expected):
    checks.append({'name': name, 'actual': actual, 'expected': expected, 'passed': actual == expected})
    save(E / 'observations.json', checks)
    if actual != expected:
        raise AssertionError(f'{name}: {actual!r} != {expected!r}')

def later_write(path, text):
    # Make compares timestamps. Ensure the modified input is newer than every output.
    time.sleep(1.1)
    write(path, text)

def snapshot(folder, label):
    dest = E / 'snapshots' / label
    dest.mkdir(parents=True)
    for p in folder.iterdir():
        if p.name in ('main.c','Makefile','config.h','unused.h','feature.h'):
            shutil.copy2(p, dest / p.name)

try:
    versions = {tool: run(cmd) for tool, cmd in {
        'uname':['uname','-a'], 'os':['cat','/etc/os-release'],
        'git':['git','--version'], 'make':['make','--version'],
        'gcc':['gcc','--version'], 'python':['python3','--version']}.items()}
    versions['research_base'] = run(['git','rev-parse','HEAD'], ROOT)
    versions['runner_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    versions['configuration'] = {'target':'main.o', 'CC':'gcc', 'CFLAGS':'-O0', 'scope':'project headers only', 'jobs':1}
    save(E / 'environment.json', versions)
    M = W / 'md-rd'
    M.mkdir()
    write(M/'main.c', '#include <stdio.h>\n#include "config.h"\nint main(void) { printf("%d\\n", VALUE); return 0; }\n')
    write(M/'config.h', '#define VALUE 1\n')
    write(M/'unused.h', '/* deliberately unused */\n')
    write(M/'Makefile', 'CC = gcc\nCFLAGS = -O0\n.PHONY: all clean\nall: app\napp: main.o\n\t$(CC) main.o -o app\nmain.o: main.c unused.h\n\t$(CC) $(CFLAGS) -c main.c -o main.o\nclean:\n\trm -f main.o app\n')
    snapshot(M, 'md-rd-initial')
    save(E/'md-rd-oracle.json', {'provenance':'INSTRUCTOR_ORACLE', 'source':'E3 PPT: A-group MD/RD example',
      'scope':{'target':'main.o','configuration':'gcc -O0','excluded':'system headers'},
      'findings':[{'type':'MISSING','target':'main.o','dependency':'config.h','basis':'main.c includes config.h; absent from prerequisites'},
      {'type':'REDUNDANT','target':'main.o','dependency':'unused.h','basis':'prerequisite declared but compiler does not read it'}]})
    run(['make'], M)
    check('MD initial output', run(['./app'], M), '1')
    check('compiler project dependencies', run(['gcc','-MM','main.c'], M), 'main.o: main.c config.h')
    later_write(M/'config.h', '#define VALUE 2\n')
    inc = run(['make'], M)
    check('MD incremental compiler absent', '-c main.c' in inc, False)
    check('MD stale incremental output', run(['./app'], M), '1')
    snapshot(M, 'md-rd-stale')
    run(['make','clean'], M)
    run(['make'], M)
    check('MD clean output', run(['./app'], M), '2')
    later_write(M/'unused.h', '/* still unused; comment changed */\n')
    rd = run(['make'], M)
    check('RD unnecessary compilation', '-c main.c' in rd, True)
    check('RD output unchanged', run(['./app'], M), '2')
    run(['make','-pn'], M)
    trace = {'status':'UNAVAILABLE', 'reason':'strace executable not available; no inferred detector graph claimed'}
    if args.strace:
        run([args.strace,'--version'], M)
        run(['make','clean'], M)
        run([args.strace,'-ff','-o',str(E/'trace.log'),'-e','trace=%file,%process','make'], M)
        lines = []
        for p in E.glob('trace.log.*'):
            for line in p.read_text().splitlines():
                if 'config.h' in line or 'unused.h' in line:
                    lines.append({'file':p.name,'line':line})
        save(E/'trace-header-access.json', lines)
        check('strace successful config.h open', any('config.h' in x['line'] and 'openat(' in x['line'] and '= -1' not in x['line'] for x in lines), True)
        trace = {'status':'CAPTURED','scope':'raw process/file syscalls only, not a BuildChecker report'}
    save(E/'trace-status.json', trace)
    C = W/'history'
    C.mkdir()
    run(['git','init','-b','main'], C)
    run(['git','config','user.name','E3 A baseline generator'], C)
    run(['git','config','user.email','e3-a-baseline@example.invalid'], C)
    write(C/'.gitignore', '*.o\napp\n')
    write(C/'config.h', '#define BASE 10\n')
    c0 = '#include <stdio.h>\n#include "config.h"\n#ifndef MODE\n#define MODE 0\n#endif\nint main(void) { printf("%d\\n", BASE + MODE); return 0; }\n'
    c1 = c0.replace('#include "config.h"', '#include "config.h"\n#include "feature.h"').replace('BASE + MODE', 'BASE + FEATURE + MODE')
    make = 'CC = gcc\nCFLAGS = -O0\n.PHONY: all clean\nall: app\napp: main.o\n\t$(CC) main.o -o app\nmain.o: main.c config.h\n\t$(CC) $(CFLAGS) -c main.c -o main.o\nclean:\n\trm -f main.o app\n'
    write(C/'main.c', c0)
    write(C/'Makefile', make)
    shas = {}
    def commit(tag):
        run(['git','add','.'], C)
        run(['git','commit','-m',tag+' instructor-derived baseline'], C)
        run(['git','tag',tag], C)
        shas[tag] = run(['git','rev-parse',tag], C)
        snapshot(C, tag)
    commit('C0')
    run(['make'], C)
    check('C0 clean output', run(['./app'], C), '10')
    run(['make','-n','-B','main.o'], C)
    later_write(C/'main.c', c1)
    write(C/'feature.h', '#define FEATURE 2\n')
    commit('C1')
    run(['make'], C)
    check('C1 incremental output', run(['./app'], C), '12')
    cmd1 = run(['make','-n','-B','main.o'], C)
    check('C1 compiler dependency contains feature.h', 'feature.h' in run(['gcc','-MM','main.c'], C), True)
    later_write(C/'feature.h', '#define FEATURE 3\n')
    run(['make'], C)
    check('C1 header stale output', run(['./app'], C), '12')
    run(['make','clean'], C)
    run(['make'], C)
    check('C1 header clean control', run(['./app'], C), '13')
    later_write(C/'feature.h', '#define FEATURE 2\n')
    run(['make','clean'], C)
    run(['make'], C)
    check('C1 restored baseline output', run(['./app'], C), '12')
    later_write(C/'Makefile', make.replace('CFLAGS = -O0','CFLAGS = -O0 -DMODE=7'))
    commit('C2')
    check('C1 C2 only Makefile changed', run(['git','diff','--name-only','C1','C2'], C), 'Makefile')
    cmd2 = run(['make','-n','-B','main.o'], C)
    check('C2 command changed', cmd1 == cmd2, False)
    run(['make'], C)
    check('C2 stale incremental output', run(['./app'], C), '12')
    run(['make','clean'], C)
    run(['make'], C)
    check('C2 clean output', run(['./app'], C), '19')
    run(['git','diff','C0','C1'], C)
    run(['git','diff','C1','C2'], C)
    run(['git','bundle','create',str(E/'history.bundle'),'--all'], C)
    run(['git','bundle','verify',str(E/'history.bundle')], C)
    save(E/'commits.json', shas)
    save(E/'history-oracle.json', {'provenance':'INSTRUCTOR_ORACLE', 'project':'E3 instructor-derived tiny C project; separate from E2 upstream clib SHAs',
      'commits':shas, 'scope':'main.o; project files only',
      'C0':{'findings':[],'clean_output':'10','compile': 'gcc -O0 -c main.c -o main.o'},
      'C1':{'findings':[{'type':'MISSING','target':'main.o','dependency':'feature.h'}],'clean_output':'12','compile':cmd1},
      'C2':{'findings':[{'type':'MISSING','target':'main.o','dependency':'feature.h'}],'incremental_output':'12','clean_output':'19','compile':cmd2},
      'expected_history':{'C0_to_C1':'new actual edge main.o -> feature.h; declared graph unchanged; new MD', 'C1_to_C2':'source/dependency graphs and MD unchanged; compile command changes by -DMODE=7'},
      'normalization':'relative POSIX paths; exclude system headers; compare same target/configuration; no real full/incremental detector result yet'})
    save(E/'summary.json', {'status':'PASS','checks':len(checks),'commands':len(commands),'trace':trace,'work':str(W)})
    hashes = {str(p.relative_to(E)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(E.rglob('*')) if p.is_file()}
    save(E/'sha256.json', hashes)
    write(ROOT/'LATEST.txt',stamp+'\n')
    print(f'EVIDENCE_DIR={E}\nCHECKS={len(checks)} PASS')
except Exception as exc:
    save(E/'summary.json', {'status':'FAIL','error':str(exc),'work':str(W),'checks':checks})
    raise
