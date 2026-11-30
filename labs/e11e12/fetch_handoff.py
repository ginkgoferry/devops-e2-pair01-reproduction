"""Download an A job's actual incremental handoff through the asynchronous API."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
from urllib.parse import urlsplit, unquote, quote
from urllib.request import urlopen
from pipeline import Failure, check_envelope, save


def relative_ref(ref, job):
    if not isinstance(ref,dict) or not isinstance(ref.get('uri'),str):
        raise Failure('SCHEMA_MISMATCH','Artifact reference required')
    uri=urlsplit(ref['uri']);name=unquote(uri.path).lstrip('/')
    if uri.scheme!='artifact' or uri.netloc!=job or uri.query or uri.fragment or uri.path.startswith('//') or not name or '\\' in name or '..' in PurePosixPath(name).parts or '.git' in PurePosixPath(name).parts:
        raise Failure('UNSAFE_ARTIFACT',ref['uri'])
    if not isinstance(ref.get('sha256'),str) or not re.fullmatch('[0-9a-f]{64}',ref['sha256']) or type(ref.get('bytes')) is not int or ref['bytes']<0:
        raise Failure('SCHEMA_MISMATCH','SHA256 and byte count required')
    return name


def fetch(url, job, target, out):
    out=Path(out).resolve()
    if out.exists():raise Failure('OUTPUT_EXISTS','Use a new handoff directory')
    parsed=urlsplit(url)
    if parsed.scheme not in ('http','https') or not parsed.netloc or parsed.query or parsed.fragment or parsed.username or parsed.password:
        raise Failure('INVALID_REQUEST','Use an HTTP(S) API base URL without credentials/query')
    if not re.fullmatch(r'job-[A-Za-z0-9-]+',job):raise Failure('INVALID_REQUEST','Invalid job_id')
    out.mkdir(parents=True)
    records=[]
    def get(path):
        with urlopen(url.rstrip('/')+path,timeout=30) as response:
            raw=response.read();headers=dict(response.headers)
            records.append({'url':url.rstrip('/')+path,'status':response.status,'headers':headers})
        save(out/'http-records.json',records)
        return raw,{k.lower():v for k,v in headers.items()}
    manifest_raw,_=get('/v1/jobs/'+job+'/artifacts')
    (out/'producer-manifest.json').write_bytes(manifest_raw)
    manifest=json.loads(manifest_raw)
    if manifest.get('job_id')!=job or manifest.get('target_commit')!=target:
        raise Failure('STALE_REPORT','Producer job/target differs from requested handoff')
    if manifest.get('status') != 'SUCCEEDED':
        raise Failure('UPSTREAM_FAILED','Producer job must have succeeded')
    stage=next((s for s in manifest.get('stages',[]) if s.get('name')=='incremental-check'),None)
    if stage is None:raise Failure('UPSTREAM_FAILED','No successful incremental-check stage')
    envelope_name=relative_ref(stage.get('artifact'),job)
    if PurePosixPath(envelope_name).name != 'incremental-check.json':
        raise Failure('ARTIFACT_TYPE_MISMATCH','Expected incremental-check.json')
    def download(ref):
        name=relative_ref(ref,job)
        if name in ('producer-manifest.json','http-records.json','handoff.json'):
            raise Failure('UNSAFE_ARTIFACT','Reserved client evidence filename')
        raw,headers=get('/v1/jobs/'+job+'/files/'+quote(name,safe='/'))
        digest=hashlib.sha256(raw).hexdigest()
        if digest!=ref['sha256'] or digest!=headers.get('x-content-sha256') or len(raw)!=ref['bytes']:
            raise Failure('ARTIFACT_HASH_MISMATCH',name)
        dest=out/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_bytes(raw)
        return raw
    envelope_raw=download(stage['artifact']);envelope=json.loads(envelope_raw)
    check_envelope(envelope,target,'incremental-check')
    if envelope.get('job_id')!=job or envelope.get('trace_id')!=manifest.get('trace_id'):
        raise Failure('SCHEMA_MISMATCH','Job/trace does not match producer manifest')
    refs=envelope.get('artifacts')
    if not isinstance(refs,list) or not refs:raise Failure('SCHEMA_MISMATCH','Referenced artifacts required')
    names=[relative_ref(ref,job) for ref in refs]
    payload_name=(PurePosixPath(envelope_name).parent/'incremental-report.json').as_posix()
    if len(names)!=len(set(names)) or payload_name not in names:
        raise Failure('SCHEMA_MISMATCH','Unique incremental-report.json reference required')
    if envelope_name in names:raise Failure('UNSAFE_ARTIFACT','Envelope cannot overwrite itself')
    for ref in refs:download(ref)
    if json.loads((out/payload_name).read_bytes()) != envelope.get('data'):
        raise Failure('ARTIFACT_HASH_MISMATCH','Report data differs from transferred bytes')
    result={'status':'DOWNLOADED','producer_job_id':job,'trace_id':envelope['trace_id'],
            'target':target,'report_sha256':hashlib.sha256(envelope_raw).hexdigest(),
            'execution_image_id':envelope.get('execution_image_id'),'source_url':url,
            'producer_status':manifest['status'],'report_path':envelope_name,'payload_path':payload_name}
    save(out/'handoff.json',result);print(json.dumps(result));return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('url','job','target','out'):p.add_argument('--'+name,required=True)
    try:fetch(**vars(p.parse_args()));return 0
    except (ValueError,OSError,KeyError,TypeError) as ex:
        print(json.dumps({'status':'FAILED','error':{'code':getattr(ex,'code','DOWNLOAD_FAILED'),'message':str(ex)}}));return 1

if __name__=='__main__':raise SystemExit(main())
