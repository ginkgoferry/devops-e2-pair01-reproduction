"""Member 1 E10 acceptance and remaining-MD evidence, 241250099."""
import argparse
import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from lab import fixture, commit, scan, patch, validate, save, buildchecker


def scenario(root, style='direct', residual=False):
    project = root / 'project'
    fixture(project, style)
    if residual:
        (project / 'helper.c').write_text('#include "extra.h"\nint helper(void){return EXTRA;}\n')
        commit(project, 'Member1: helper has an additional undeclared header')
    report = scan(project)
    save(root / 'fixed-md-report.json', report)
    selected = dict(report)
    if residual:
        selected['findings'] = [f for f in report['findings'] if f['target'] == 'main.o']
    diff, plan = patch(project, selected)
    candidate = root / 'candidate.patch'
    candidate.write_text(diff)
    save(root / 'patch-plan.json', plan)
    before = (project / 'Makefile').read_bytes()
    (root / 'Makefile.before').write_bytes(before)
    result = validate(project, candidate, root / 'validation')
    after = (project / 'Makefile').read_bytes()
    (root / 'Makefile.after').write_bytes(after)
    save(root / 'source-hashes.json', {
        'before': hashlib.sha256(before).hexdigest(),
        'after': hashlib.sha256(after).hexdigest(),
        'project_commit': report['commit'], 'style': style})
    if residual:
        assert result['checks']['build'] is True
        assert result['checks']['test'] is True
        assert result['checks']['header_change'] is True
        assert result['checks']['no_missing'] is False
        assert result['accepted'] is False and result['rollback'] is True
        assert before == after
    else:
        assert set(result['checks']) == {'patch_applies','build','test','header_change','no_missing'}
        assert all(result['checks'].values()) and result['accepted'] is True
        assert b'unused.h' in after
        assert [l for l in before.splitlines() if l.startswith(b'	')] == [l for l in after.splitlines() if l.startswith(b'	')]
        if style == 'macro':
            assert b'main.o: $(DEPS)' in after
            assert b'DEPS = main.c unused.h config.h' in after
        if style == 'mixed':
            assert b'HEADERS = unused.h' in after
            assert b'main.o: main.c $(HEADERS) config.h' in after
    return result


class Member1Acceptance(unittest.TestCase):
    def test_macro_acceptance_preserves_rule_and_recipe(self):
        with tempfile.TemporaryDirectory() as d:
            scenario(Path(d), 'macro')

    def test_mixed_acceptance_preserves_variable(self):
        with tempfile.TemporaryDirectory() as d:
            scenario(Path(d), 'mixed')

    def test_build_success_with_remaining_md_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            scenario(Path(d), residual=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for name, style, residual in [('accept-direct','direct',False),('accept-macro','macro',False),('accept-mixed','mixed',False),('remaining-md','direct',True)]:
        folder = out / name
        folder.mkdir()
        result = scenario(folder, style, residual)
        if not residual:
            report = buildchecker(folder / 'project', folder / 'buildchecker')
            assert not any(f['type']=='MISSING' for f in report['findings'])
            assert any(f['type']=='REDUNDANT' and f['dependency']=='unused.h' for f in report['findings'])
        rows.append({'case':name,'accepted':result['accepted'],'passed':True})
    save(out / 'member1-results.json', rows)
    print(json.dumps(rows))


if __name__ == '__main__':
    main()
