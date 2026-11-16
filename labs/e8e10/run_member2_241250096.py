"""Member 2 evidence entry point. E10 acceptance is deliberately separate."""
import argparse
import shutil
from pathlib import Path
from lab import fixture, scan, patch, commit, run, save
from run_leader_241051006 import verify


def record(stage, out):
    # Reuse public assertions for all three styles and source preservation.
    verify(stage, out)
    if stage == 'e8':
        p = out / 'stale-project'
        fixture(p)
        old = scan(p)
        save(out / 'stale-input.json', old)
        (p / 'unused.h').write_text('/* C1 */\n')
        commit(p, 'C1 invalidate old report')
        before = (p / 'Makefile').read_bytes()
        try:
            patch(p, old)
        except ValueError as e:
            assert str(e) == 'STALE_REPORT'
            save(out / 'expected-failure.json', dict(error=str(e), report_commit=old['commit'],
                project_head=run(['git','rev-parse','HEAD'],p).strip(), source_unchanged=before == (p/'Makefile').read_bytes()))
        else:
            raise AssertionError('stale report accepted')
    else:
        p = out / 'shared-macro'
        fixture(p, 'macro')
        mf = p / 'Makefile'
        mf.write_text(mf.read_text().replace('helper.o: helper.c', 'helper.o: helper.c $(DEPS)'))
        commit(p, 'share DEPS across object targets')
        before = scan(p)
        save(out / 'shared-input.json', before)
        diff, plan = patch(p, before)
        candidate = out / 'shared.patch'
        candidate.write_text(diff)
        save(out / 'shared-plan.json', plan)
        dest = out / 'shared-apply-demo'
        shutil.copytree(p, dest)
        run(['git','apply','--check',str(candidate)], dest)
        run(['git','apply',str(candidate)], dest)
        after = scan(dest)
        save(out / 'shared-after.json', after)
        assert dict(type='REDUNDANT', target='helper.o', dependency='config.h') in after['findings']
        assert not run(['git','status','--porcelain'],p)
        save(out/'shared-impact.json', dict(source_unchanged=True, added_helper_dependency='config.h',
            consequence='REDUNDANT(helper.o, config.h)', scope='simple shared variables; no target isolation guarantee'))
    save(out / 'e10-expectations.json', dict(program_output='1', after_header_change='2',
        failures=['STALE_REPORT','UNSAFE_PATH','MISSING_INPUT','UNSUPPORTED_TARGET'], e10_status='future'))

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['e8','e9'])
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    record(args.stage, args.out.resolve())
