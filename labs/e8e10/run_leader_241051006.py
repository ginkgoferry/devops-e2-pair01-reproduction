"""Record leader-owned E8/E9 evidence; run inside the course Linux image."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path

from lab import demo, patch, run, save, scan


def verify(stage, out):
    demo(stage, out, 'B')
    if stage == 'e8':
        project = out / 'project'
        report = json.loads((out / 'fixed-md-report.json').read_text())
        assert report['commit'] == run(['git', 'rev-parse', 'HEAD'], project).strip()
        assert sorted((f['type'], f['target'], f['dependency']) for f in report['findings']) == [
            ('MISSING', 'main.o', 'config.h'), ('REDUNDANT', 'main.o', 'unused.h')]
        before = (project / 'Makefile').read_bytes()
        run(['git', 'apply', '--check', str((out / 'candidate.patch').resolve())], project)
        assert json.loads((out / 'expected-failure.json').read_text()) == {'error': 'STALE_REPORT'}
        rejected = {}
        for reason, dependency, target in [
            ('UNSAFE_PATH', '../escape.h', 'main.o'),
            ('MISSING_INPUT', 'absent.h', 'main.o'),
            ('UNSUPPORTED_TARGET', 'config.h', 'unknown.o'),
        ]:
            bad = dict(report, findings=[{'type': 'MISSING', 'target': target, 'dependency': dependency}])
            try:
                patch(project, bad)
            except ValueError as error:
                assert str(error) == reason, str(error)
                rejected[reason] = {'error': str(error), 'source_unchanged': before == (project / 'Makefile').read_bytes()}
            else:
                raise AssertionError('Expected rejection ' + reason)
            assert rejected[reason]['source_unchanged']
        save(out / 'leader-rejections.json', rejected)
        assert before == (project / 'Makefile').read_bytes()
        assert not run(['git', 'status', '--porcelain'], project)
        save(out / 'leader-checks.json', {'passed': True, 'expected_program_output': '1',
             'candidate_applies': True, 'source_unchanged': True,
             'makefile_sha256': hashlib.sha256(before).hexdigest()})
    else:
        rows = []
        for style in ['direct', 'macro', 'mixed']:
            project = out / style
            report = scan(project)
            save(out / (style + '-input.json'), report)
            candidate = out / (style + '.patch')
            before = (project / 'Makefile').read_bytes()
            diff, edits = patch(project, report)
            assert candidate.read_text() == diff
            assert edits == [{'target': 'main.o', 'dependency': 'config.h', 'style': style}]
            run(['git', 'apply', '--check', str(candidate.resolve())], project)
            copy = out / ('check-' + style)
            shutil.copytree(project, copy)
            run(['git', 'apply', str(candidate.resolve())], copy)
            after = (copy / 'Makefile').read_text()
            if style == 'direct':
                assert 'main.o: main.c unused.h config.h\n' in after
            elif style == 'macro':
                assert 'DEPS = main.c unused.h config.h\n' in after
                assert 'main.o: $(DEPS)\n' in after
            else:
                assert 'HEADERS = unused.h\n' in after
                assert 'main.o: main.c $(HEADERS) config.h\n' in after
            assert [line for line in before.decode().splitlines() if line.startswith('\t')] == [line for line in after.splitlines() if line.startswith('\t')]
            assert before == (project / 'Makefile').read_bytes()
            assert not run(['git', 'status', '--porcelain'], project)
            if style == 'macro':
                copy.rename(out / 'apply-demo')
            rows.append({'style': style, 'commit': report['commit'], 'patch_applies': True,
                         'recipe_preserved': True, 'source_unchanged': True,
                         'makefile_sha256': hashlib.sha256(before).hexdigest()})
        save(out / 'leader-checks.json', {'passed': True, 'styles': rows})
    print('LEADER_VERIFIED', stage, out)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['e8', 'e9'])
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    verify(args.stage, args.out.resolve())
