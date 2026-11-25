"""Save the complete E10 matrix and leader's header-change rejection evidence."""
import argparse
import hashlib
from pathlib import Path
from lab import fixture, commit, scan, patch, validate, demo, save, run


def execute(out):
    out.mkdir(parents=True, exist_ok=False)
    demo('e10', out / 'matrix', 'B')
    fault = out / 'header-change-failure'
    fault.mkdir()
    project = fault / 'project'
    fixture(project)
    source = project / 'main.c'
    source.write_text(source.read_text().replace('VALUE+helper()', '1+helper()'))
    commit(project, 'leader: keep initial output but ignore header value')
    report = scan(project)
    save(fault / 'input-report.json', report)
    diff, plan = patch(project, report)
    candidate = fault / 'candidate.patch'
    candidate.write_text(diff)
    save(fault / 'patch-plan.json', plan)
    before = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in project.iterdir() if p.is_file()}
    (fault / 'source-before.Makefile').write_bytes((project / 'Makefile').read_bytes())
    verdict = validate(project, candidate, fault / 'validation')
    assert verdict['checks'] == {'patch_applies': True, 'build': True, 'test': True,
                                'header_change': False, 'no_missing': True}
    assert not verdict['accepted'] and verdict['rollback'] and verdict['source_unchanged']
    after = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in project.iterdir() if p.is_file()}
    assert before == after
    save(fault / 'source-hashes.json', {'before': before, 'after': after})
    run(['git', 'bundle', 'create', str((fault / 'history.bundle').resolve()), 'HEAD'], project)
    save(out / 'leader-result.json', {'matrix_passed': True, 'matrix_rows': 3,
         'independent_header_failure_passed': True, 'source_unchanged': True})
    print('LEADER_E10_PASS', out)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    execute(p.parse_args().out.resolve())
