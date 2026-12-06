"""Prepare public E11-B requests from original clib history and recorded B fixed input."""
import argparse
import hashlib
import json
from pathlib import Path
from pipeline import ROOT, Failure, save
from prepare_clib import prepare


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,required=True)
    parser.add_argument('--fixed-input',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args()
    out=args.out.resolve()
    if out==(ROOT/'data').resolve() or not out.is_relative_to((ROOT/'data').resolve()):
        raise Failure('INVALID_REQUEST','Prepare below data/ in this checkout')
    raw=args.fixed_input.read_bytes(); original=json.loads(raw)
    data=original['data']
    if data.get('profile')!='clib-e3-posix' or 'NOT_A_GROUP_REPORT' not in data.get('source',''):
        raise Failure('INVALID_REQUEST','Use the recorded B fixed-input fixture, not an A acknowledgement')
    config=prepare(args.source,out)
    target=config['commits']['C0']
    if data.get('commit')!=target:
        raise Failure('STALE_REPORT','The recorded clib repair fixture must be C0')
    (out/'recorded-b-input.json').write_bytes(raw)
    fixed_path=out/'fixed-md.json'
    save(fixed_path,{'schema_version':'e11e12-1','kind':'fixed-md',
         'status':'SUCCEEDED','commit':target,'data':data,
         'source_report':{'job_id':'recorded-b-input','trace_id':'recorded-b-input',
         'uri':'artifact://recorded-b-input/incremental-check.json',
         'sha256':hashlib.sha256(raw).hexdigest()},
         'source':'RECORDED_B_FIXED_INPUT_NOT_A_GROUP_REPORT'})
    broken='FROM python:3.13-slim\nWORKDIR /work\nCOPY . ./\nRUN make clib-configure\nCMD ["./clib-configure", "--version"]\n'
    (out/'Dockerfile.broken').write_text(broken)
    pinned='python:3.13-slim@sha256:70729b46c69b4f1e97c4822c1af3df53a1476cf5ddc6c087c0c10bc3a5678c2f'
    candidate=broken.replace('python:3.13-slim',pinned).replace('RUN make clib-configure',
        'RUN apt-get update && apt-get install -y --no-install-recommends build-essential git strace libcurl4-openssl-dev && rm -rf /var/lib/apt/lists/*\nRUN make clib-configure')
    (out/'candidate.Dockerfile').write_text(candidate)
    request={'mode':'e11-b','profile':'clib-e3-posix','repo':str(out/'repo'),
        'base':target,'target':target,'candidate':str(out/'candidate.Dockerfile'),
        'broken_dockerfile':str(out/'Dockerfile.broken'),'fixed_report':str(fixed_path),
        'fixed_report_sha256':hashlib.sha256(fixed_path.read_bytes()).hexdigest(),
        'expected_output':'2.8.5','build_timeout':600}
    from clib_pipeline import check_request
    check_request(request)
    save(out/'e11-b.json',request)
    pending=dict(request,mode='e12',target=config['commits']['C1'])
    pending.pop('fixed_report')
    save(out/'e12-pending.json',pending)
    save(out/'leader-input-provenance.json',{
        'recorded_input_sha256':hashlib.sha256(raw).hexdigest(),
        'candidate_sha256':hashlib.sha256(candidate.encode()).hexdigest(),
        'source':'member2 recorded B fixed clib fixture and E3/E5 dependency-install pattern',
        'new_model_call':False,'formal_a_report':False,
        'e11_b_base_equals_target':'fixed-report repair of original C0; not an incremental-history demonstration',
        'e12_readiness':'A_ADAPTER_REQUIRED; comparison follows original C0 to C1 agreement; confirm findings against actual A report'})
    print(json.dumps({'status':'PREPARED','request':str(out/'e11-b.json'),'formal_e12':'PENDING'}))


if __name__=='__main__':
    main()
