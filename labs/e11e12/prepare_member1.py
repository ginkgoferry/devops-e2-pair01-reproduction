"""Create macro/mixed E11-B inputs in fresh directories; preserve source."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'labs/e8e10'))
from lab import fixture, commit, scan, save


def prepare(out, style, candidate):
    out.mkdir(parents=True, exist_ok=False)
    project = out / 'project'
    fixture(project, style)
    broken = 'FROM python:3.13-slim\nWORKDIR /work\nCOPY main.c helper.c config.h extra.h unused.h Makefile ./\nRUN make app\nCMD ["./app"]\n'
    (project / 'Dockerfile.broken').write_text(broken)
    base = commit(project, 'Member1 base with broken Dockerfile')
    (project / 'main.c').write_text('#include "extra.h"\n' + (project / 'main.c').read_text())
    target = commit(project, 'Member1 target adds extra.h')
    fixed = scan(project)
    fixed_path=out/'fixed-md.json'
    save(fixed_path, {'schema_version':'e11e12-1','kind':'fixed-md','status':'SUCCEEDED','commit':target,'data':fixed,
        'source_report':{'job_id':'controlled-member-sample','trace_id':'controlled-member-sample',
        'uri':'artifact://controlled-member-sample/incremental-check.json',
        'sha256':hashlib.sha256(json.dumps(fixed,sort_keys=True).encode()).hexdigest()},
        'source':'CONTROLLED_SAMPLE_NOT_A_GROUP_REPORT'})
    candidate_copy = out / 'candidate.Dockerfile'
    candidate_copy.write_bytes(candidate.read_bytes())
    save(out / 'request.json', {'mode':'e11-b','repo':str(project),'base':base,'target':target,'candidate':str(candidate_copy),'fixed_report':str(fixed_path),'fixed_report_sha256':hashlib.sha256(fixed_path.read_bytes()).hexdigest(),'expected_output':'1','build_timeout':600})
    save(out / 'dataset.json', {'source':'course-generated controlled sample','style':style,'base_commit':base,'target_commit':target,'candidate_sha256':hashlib.sha256(candidate_copy.read_bytes()).hexdigest(),'candidate_source':str(candidate),'real_project':False})
    (out / 'Makefile.before').write_bytes((project / 'Makefile').read_bytes())
    print(out / 'request.json')


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('--out',type=Path,required=True); p.add_argument('--style',choices=['macro','mixed'],required=True); p.add_argument('--candidate',type=Path,required=True)
    a=p.parse_args(); prepare(a.out.resolve(),a.style,a.candidate.resolve())
