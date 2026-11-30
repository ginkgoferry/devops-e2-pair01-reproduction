"""Student A matrix: preserve all sixty reports and a nested-header extension."""
import argparse
import csv
import json
from pathlib import Path
from statistics import median
from lab import fixture,scan,save,commit,buildchecker,run


def execute(out):
    out.mkdir(parents=True,exist_ok=False);p=out/'project';fixture(p)
    previous=scan(p);save(out/'baseline.json',previous);rows=[]
    cases=['unchanged','body','include','declaration','flags','header','nested-header']
    for case in cases:
        if case=='body':(p/'helper.c').write_text('int helper(void){return 0+0;}\n')
        if case=='include':(p/'main.c').write_text('#include "extra.h"\n'+(p/'main.c').read_text())
        if case=='declaration':(p/'Makefile').write_text((p/'Makefile').read_text().replace('main.c unused.h','main.c unused.h config.h extra.h'))
        if case=='flags':(p/'Makefile').write_text((p/'Makefile').read_text().replace('-O0','-O1'))
        if case=='header':(p/'config.h').write_text('#include "extra.h"\n#define VALUE 1\n')
        if case=='nested-header':
            (p/'include').mkdir();(p/'include/leaf.h').write_text('#define LEAF 0\n')
            (p/'extra.h').write_text('#include "include/leaf.h"\n#define EXTRA 0\n')
        if case!='unchanged':commit(p,case)
        save(out/(case+'-inputs.json'),{f.relative_to(p).as_posix():f.read_text() for f in p.rglob('*') if f.is_file() and '.git' not in f.parts})
        for repeat in range(1,6):
            inc,full=scan(p,previous),scan(p)
            equal=all(inc[k]==full[k] for k in ['actual','declared','findings'])
            save(out/f'{case}-r{repeat}-incremental.json',inc);save(out/f'{case}-r{repeat}-full.json',full)
            assert equal
            assert len(inc['reused'])==(2 if case in ['unchanged','body','declaration'] else 0)
            if case=='nested-header':
                assert inc['actual']['main.o']==['config.h','extra.h','include/leaf.h','main.c']
                assert inc['findings']==[{'type':'MISSING','target':'main.o','dependency':'include/leaf.h'},
                                          {'type':'REDUNDANT','target':'main.o','dependency':'unused.h'}]
            rows.append(dict(case=case,repeat=repeat,equal=equal,incremental_s=inc['elapsed_s'],full_s=full['elapsed_s'],reused=len(inc['reused']),refreshed=len(inc['refreshed'])))
        save(out/(case+'.json'),inc);previous=inc
    with (out/'results.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    summary=[]
    for case in cases:
        group=[r for r in rows if r['case']==case];a=[r['incremental_s'] for r in group];b=[r['full_s'] for r in group]
        summary.append(dict(case=case,n=5,inc_median_s=median(a),full_median_s=median(b),inc_min_s=min(a),inc_max_s=max(a),full_over_inc=median(b)/median(a)))
    with (out/'performance-summary.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    buildchecker(p,out/'final-buildchecker')
    run(['git','bundle','create',str(out/'history.bundle'),'--all'],p)
    save(out/'gate.json',dict(track='A',passed=True,rows=35,required_rows=30,extension_rows=5))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();execute(a.out.resolve())
