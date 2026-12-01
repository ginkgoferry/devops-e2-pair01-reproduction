"""Four HTTP roles backed by the maintained same-image E12 pipeline."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT/'labs/e11e12'), str(ROOT/'labs/e13e14')]
from pipeline import execute as pipeline_execute
from runtime_http import Dispatch


def host_path(value):
    path = ROOT/value[len('/course/'):] if value.startswith('/course/') else Path(value)
    path = path.resolve()
    if not path.is_relative_to((ROOT/'data').resolve()):
        raise ValueError('Inputs must be inside this checkout data/')
    return str(path)


def execute(request, out):
    out = Path(out).resolve()
    if out.exists() or out == ROOT/'work' or not out.is_relative_to((ROOT/'work').resolve()):
        raise ValueError('Use a fresh directory below work/')
    request = dict(request)
    for field in ('repo', 'candidate', 'broken_dockerfile', 'fixed_report'):
        if field in request:
            request[field] = host_path(request[field])
    if request.get('mode') != 'e12':
        raise ValueError('Four-service orchestration requires mode=e12')
    dispatch = Dispatch(out)
    result = pipeline_execute(request, out, runtime_factory=dispatch.runtime, draft_builder=dispatch.draft)
    result['deployment'] = 'four HTTP roles; offline DRAFT-image workers launched only by DRAFT'
    from pipeline import save
    save(out/'result.json', result)
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--request', type=Path, required=True)
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    r = execute(json.loads(a.request.read_text()), a.out)
    print(json.dumps({k: r.get(k) for k in ('status', 'job_id', 'trace_id', 'error')}))
    return 0 if r['status'] == 'SUCCEEDED' else 1


if __name__ == '__main__':
    raise SystemExit(main())
