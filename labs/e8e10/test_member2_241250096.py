"""Member 2: rejection atomicity and macro/shared-variable behavior."""
import tempfile
import unittest
from pathlib import Path
from lab import fixture, scan, patch, commit, run


class Member2E8Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / 'project'
        fixture(self.p)

    def reject(self, report, reason):
        before = {p.name: p.read_bytes() for p in self.p.iterdir() if p.is_file()}
        status = run(['git', 'status', '--porcelain'], self.p)
        with self.assertRaisesRegex(ValueError, '^' + reason + '$'):
            patch(self.p, report)
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.p.iterdir() if p.is_file()})
        self.assertEqual(status, run(['git', 'status', '--porcelain'], self.p))

    def test_real_old_commit_rejected(self):
        report = scan(self.p)
        (self.p / 'unused.h').write_text('/* new revision */\n')
        commit(self.p, 'C1 make report stale')
        self.reject(report, 'STALE_REPORT')

    def test_unknown_target_after_valid_edit_is_atomic(self):
        report = scan(self.p)
        report['findings'].append(dict(type='MISSING', target='unknown.o', dependency='config.h'))
        self.reject(report, 'UNSUPPORTED_TARGET')

    def test_stale_report_precedes_invalid_dependency(self):
        report = scan(self.p)
        report.update(commit='0' * 40, findings=[dict(type='MISSING', target='unknown.o', dependency='../bad.h')])
        self.reject(report, 'STALE_REPORT')

    def test_missing_and_unsafe_input_preserve_sources(self):
        for dependency, reason in [('absent.h', 'MISSING_INPUT'), ('../config.h', 'UNSAFE_PATH')]:
            report = scan(self.p)
            report['findings'] = [dict(type='MISSING', target='main.o', dependency=dependency)]
            self.reject(report, reason)


class Member2E9Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / 'macro'
        fixture(self.p, 'macro')

    def apply_copy(self, report):
        import shutil
        before = (self.p / 'Makefile').read_bytes()
        diff, plan = patch(self.p, report)
        self.assertEqual(before, (self.p / 'Makefile').read_bytes())
        candidate = Path(self.tmp.name) / 'macro.patch'
        candidate.write_text(diff)
        copy = Path(self.tmp.name) / 'apply-demo'
        shutil.copytree(self.p, copy)
        run(['git', 'apply', '--check', str(candidate)], copy)
        run(['git', 'apply', str(candidate)], copy)
        after = (copy / 'Makefile').read_text()
        self.assertEqual([l for l in before.decode().splitlines() if l.startswith('\t')],
                         [l for l in after.splitlines() if l.startswith('\t')])
        self.assertIn('main.o: $(DEPS)\n', after)
        self.assertIn('unused.h', after)
        return copy, plan

    def test_macro_changes_definition_only(self):
        copy, plan = self.apply_copy(scan(self.p))
        self.assertIn('DEPS = main.c unused.h config.h\n', (copy / 'Makefile').read_text())
        self.assertEqual(plan, [dict(target='main.o', dependency='config.h', style='macro')])

    def test_shared_variable_adds_redundant_edge_to_other_target(self):
        mf = self.p / 'Makefile'
        mf.write_text(mf.read_text().replace('helper.o: helper.c', 'helper.o: helper.c $(DEPS)'))
        commit(self.p, 'shared DEPS used by helper')
        before = scan(self.p)
        copy, plan = self.apply_copy(before)
        after = scan(copy)
        self.assertNotIn('config.h', before['declared']['helper.o'])
        self.assertIn('config.h', after['declared']['helper.o'])
        self.assertIn(dict(type='REDUNDANT', target='helper.o', dependency='config.h'), after['findings'])
        self.assertFalse(any(f['type'] == 'MISSING' for f in after['findings']))
        self.assertEqual(len(plan), 1)

    def test_duplicate_macro_missing_added_once(self):
        report = scan(self.p)
        report['findings'] *= 3
        copy, plan = self.apply_copy(report)
        self.assertEqual((copy / 'Makefile').read_text().count('config.h'), 1)
        self.assertEqual(len(plan), 1)

    def test_existing_macro_dependency_is_noop(self):
        mf = self.p / 'Makefile'
        mf.write_text(mf.read_text().replace('DEPS = main.c unused.h', 'DEPS = main.c unused.h config.h'))
        commit(self.p, 'already declared')
        report = scan(self.p)
        report['findings'].append(dict(type='MISSING', target='main.o', dependency='config.h'))
        self.assertEqual(patch(self.p, report), ('', []))

if __name__ == '__main__':
    unittest.main()
