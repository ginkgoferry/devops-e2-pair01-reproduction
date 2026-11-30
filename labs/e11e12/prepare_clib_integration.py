"""Leader requests for A's merged detector and the maintained B repair adapter."""
import argparse
import hashlib
import json
from pathlib import Path
from pipeline import ROOT, Failure, save
from prepare_clib import prepare


def container_path(path):
    """Requests always target /course, even when preparation runs on the host."""
    return str(Path('/course') / Path(path).resolve().relative_to(ROOT.resolve()))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--candidate-input', type=Path, required=True,
                   help='Previous verified clib preparation directory')
    p.add_argument('--out', type=Path, required=True)
    a = p.parse_args()
    out = a.out.resolve()
    if out == (ROOT/'data').resolve() or not out.is_relative_to((ROOT/'data').resolve()):
        raise Failure('INVALID_REQUEST', 'Prepare in a new data subdirectory')
    contents = {name: (a.candidate_input/name).read_bytes()
                for name in ('candidate.Dockerfile', 'Dockerfile.broken')}
    config = prepare(a.source, out)
    for name, raw in contents.items(): (out/name).write_bytes(raw)
    c0, c1 = (config['commits'][name] for name in ('C0', 'C1'))
    base = {'mode': 'e12', 'profile': 'clib-e3-posix', 'repo': container_path(out/'repo'),
            'candidate': container_path(out/'candidate.Dockerfile'),
            'broken_dockerfile': container_path(out/'Dockerfile.broken'),
            'expected_output': '2.8.5', 'build_timeout': 600}
    save(out/'e12-c0-repair.json', dict(base, base=c0, target=c0))
    save(out/'e12-c0-c1.json', dict(base, base=c0, target=c1))
    save(out/'integration-provenance.json', {
        'a_implementation': 'labs/e11e12/a_clib.py',
        'a_implementation_sha256': hashlib.sha256((ROOT/'labs/e11e12/a_clib.py').read_bytes()).hexdigest(),
        'candidate_source': str(a.candidate_input.resolve()),
        'inputs': {name: hashlib.sha256(raw).hexdigest() for name, raw in contents.items()},
        'new_model_api_call': False,
        'repair_pair': 'C0 -> C0: original COMMON_SRC problem',
        'comparison_pair': 'C0 -> C1: upstream COMMON_SRC fix, remaining headers may still be missing',
        'report_source': 'A detection regenerated inside this job DRAFT image; not the archived A image'})
    print(json.dumps({'status': 'PREPARED', 'out': str(out), 'requests': ['e12-c0-repair.json', 'e12-c0-c1.json']}))


if __name__ == '__main__': main()
