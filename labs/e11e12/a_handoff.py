"""Verify A's exported report before B consumption; no network or repair."""
import argparse
from pathlib import Path
from pipeline import check_envelope,load_artifact,Failure


def verify(path,sha256,commit,image_id):
    report=load_artifact(path,sha256)
    check_envelope(report,commit,'incremental-check')
    payload=report['data']
    if payload.get('commit')!=commit:raise Failure('STALE_REPORT','Payload commit mismatch')
    if payload.get('profile')!='clib-e3-posix' or payload.get('schema_version')!='e8e10-1':
        raise Failure('SCHEMA_MISMATCH','Expected clib-e3-posix / e8e10-1')
    if payload.get('configuration_id')!='clib-posix-default':raise Failure('CONFIGURATION_MISMATCH','Build configuration differs')
    if report.get('execution_image_id')!=image_id or payload.get('execution_image_id')!=image_id:
        raise Failure('IMAGE_MISMATCH','Reproduce with the recorded execution image')
    return report


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--report',type=Path,required=True);p.add_argument('--sha256',required=True)
    p.add_argument('--commit',required=True);p.add_argument('--image-id',required=True);a=p.parse_args()
    verify(a.report,a.sha256,a.commit,a.image_id);print('VERIFIED')
