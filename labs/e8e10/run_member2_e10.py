"""Member 2 rejection matrix; preserve exact Makefile bytes and failed builds."""
import argparse
import csv
import difflib
from pathlib import Path
from lab import fixture,scan,patch,validate,save,buildchecker


def execute(out):
    if out.exists():raise ValueError('OUTPUT_EXISTS')
    out.mkdir(parents=True)
    p=out/'project';fixture(p)
    report=scan(p);save(out/'input-report.json',report)
    diff,plan=patch(p,report);candidate=out/'candidate.patch';candidate.write_text(diff);save(out/'plan.json',plan)
    rows=[]
    def check(name, candidate, fail=False, expected=None):
        before=(p/'Makefile').read_bytes();(out/(name+'-before.Makefile')).write_bytes(before)
        r=validate(p,candidate,out/name,fail)
        if r['error']:(out/name/'error.log').write_text(r['error']+'\n')
        after=(p/'Makefile').read_bytes();(out/(name+'-after.Makefile')).write_bytes(after)
        passed=r['accepted'] is False and r['rollback'] is True and r['source_unchanged'] is True and before==after
        if expected:passed=passed and r['checks'].get(expected) is False
        if name=='compile-failure':passed=passed and not r['checks'].get('build',False) and 'COMMAND_FAILED' in (r['error'] or '')
        rows.append({'case':name,'passed':passed})
        assert passed,r
    check('test-rejection',candidate,True,'test')
    accepted=validate(p,candidate,out/'accept');assert accepted['accepted'] and len(accepted['checks'])==5 and all(accepted['checks'].values())
    broken=out/'broken.patch';broken.write_text('invalid patch\n');check('bad-patch-after-accept',broken)
    original=(p/'Makefile').read_text();bad=original.replace('gcc $(CFLAGS) -c main.c -o main.o','gcc -invalid-member2-option -c main.c -o main.o')
    compile_patch=out/'compile-failure.patch';compile_patch.write_text(''.join(difflib.unified_diff(original.splitlines(True),bad.splitlines(True),fromfile='a/Makefile',tofile='b/Makefile')))
    check('compile-failure',compile_patch)
    buildchecker(p,out/'accepted-buildchecker')
    with (out/'results.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=['case','passed']);w.writeheader();w.writerows(rows)
    save(out/'gate.json',{'passed':all(r['passed'] for r in rows),'rows':len(rows)})

if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',type=Path,required=True);args=a.parse_args();execute(args.out.resolve())
