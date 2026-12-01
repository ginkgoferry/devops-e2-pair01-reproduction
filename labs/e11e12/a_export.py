"""Create a root-path transport view of one A archived version.

Payload, commit, job, trace and image identity are preserved. Only artifact URI
paths are rebased. The resulting envelope has its own SHA and source provenance;
it never overwrites the runtime envelope or pretends the two byte streams match.
"""
import argparse,hashlib,json,re
from pathlib import Path,PurePosixPath
from urllib.parse import urlsplit,unquote


def export(evidence,label,out):
    evidence=Path(evidence).resolve();out=Path(out).resolve()
    if label not in ('C0','C1','C2'):raise ValueError('Unknown version label')
    if out.exists():raise ValueError('OUTPUT_EXISTS')
    source=evidence/label/'incremental-check.json';raw=source.read_bytes();report=json.loads(raw)
    if (report.get('schema_version'),report.get('kind'),report.get('status'))!=('e11e12-1','incremental-check','SUCCEEDED'):
        raise ValueError('SCHEMA_MISMATCH')
    payload=report['data'];commit=report['commit'];image=report['execution_image_id']
    if not re.fullmatch('[0-9a-f]{40}',commit) or payload.get('commit')!=commit:raise ValueError('STALE_REPORT')
    if payload.get('execution_image_id')!=image or payload.get('key',{}).get('image_id')!=image:raise ValueError('IMAGE_MISMATCH')
    if (payload.get('schema_version'),payload.get('profile'),payload.get('configuration_id'))!=('e8e10-1','clib-e3-posix','clib-posix-default'):
        raise ValueError('SCHEMA_MISMATCH')
    transfers=[];names=set();bound=False
    for ref in report['artifacts']:
        u=urlsplit(ref['uri']);name=unquote(u.path).lstrip('/');parts=PurePosixPath(name).parts
        if u.scheme!='artifact' or u.netloc!=report['job_id'] or u.query or u.fragment or u.path.startswith('//') or '\\' in name or '..' in parts or '.git' in parts or len(parts)<2 or parts[0]!=label:
            raise ValueError('UNSAFE_ARTIFACT')
        original=(evidence/name).resolve()
        if not original.is_relative_to(evidence) or original.is_symlink():raise ValueError('UNSAFE_ARTIFACT')
        data=original.read_bytes();digest=hashlib.sha256(data).hexdigest()
        if digest!=ref['sha256'] or len(data)!=ref['bytes']:raise ValueError('ARTIFACT_HASH_MISMATCH')
        relative=PurePosixPath(*parts[1:]).as_posix()
        if relative in names or relative in ('incremental-check.json','transport-provenance.json','handoff.json'):raise ValueError('UNSAFE_ARTIFACT')
        if relative=='incremental-report.json':
            if json.loads(data)!=payload:raise ValueError('ARTIFACT_HASH_MISMATCH')
            bound=True
        names.add(relative);transfers.append((relative,data,dict(ref,uri='artifact://'+report['job_id']+'/'+relative)))
    if not bound:raise ValueError('incremental-report.json required')
    out.mkdir(parents=True)
    for relative,data,_ in transfers:
        dest=out/relative;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(data)
    transported=dict(report,artifacts=[ref for _,_,ref in transfers])
    new=json.dumps(transported,ensure_ascii=False,indent=2).encode()+b'\n';(out/'incremental-check.json').write_bytes(new)
    provenance=dict(source_envelope=source.relative_to(evidence).as_posix(),source_sha256=hashlib.sha256(raw).hexdigest(),
        exported_sha256=hashlib.sha256(new).hexdigest(),change='artifact URI prefix only; payload and runtime identities preserved',
        label=label,commit=commit,job_id=report['job_id'],trace_id=report['trace_id'],execution_image_id=image)
    (out/'transport-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n')
    (out/'incremental-check.sha256').write_text(provenance['exported_sha256']+'\n')
    return provenance


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);p.add_argument('--label',choices=['C0','C1','C2'],required=True);p.add_argument('--out',type=Path,required=True)
    print(json.dumps(export(**vars(p.parse_args()))))
