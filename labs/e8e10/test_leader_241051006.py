"""Leader-owned E8 preconditions and E9 dependency deduplication."""
import copy
import tempfile
import unittest
from pathlib import Path

from lab import commit, fixture, patch, run, scan


class LeaderPatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.p = Path(self.tmp.name) / 'sample'
        fixture(self.p)
        self.report = scan(self.p)

    def missing(self, dependency='config.h', target='main.o'):
        return {'type': 'MISSING', 'target': target, 'dependency': dependency}

    def report_with(self, *findings):
        return dict(self.report, findings=list(findings))

    def assert_rejected_unchanged(self, report, reason):
        before = {p.name: p.read_bytes() for p in self.p.iterdir() if p.is_file()}
        with self.assertRaisesRegex(ValueError, '^' + reason + '$'):
            patch(self.p, report)
        after = {p.name: p.read_bytes() for p in self.p.iterdir() if p.is_file()}
        self.assertEqual(before, after)
        self.assertEqual(run(['git', 'status', '--porcelain'], self.p), '')

    def test_e8_missing_dependency_is_rejected(self):
        self.assert_rejected_unchanged(self.report_with(self.missing('missing.h')), 'MISSING_INPUT')

    def test_e8_missing_makefile_is_rejected(self):
        (self.p / 'Makefile').unlink()
        with self.assertRaisesRegex(ValueError, '^MISSING_INPUT$'):
            patch(self.p, self.report)
        self.assertFalse((self.p / 'Makefile').exists())

    def test_e8_stale_report_checked_before_input(self):
        report = self.report_with(self.missing('missing.h'))
        report['commit'] = '0' * 40
        self.assert_rejected_unchanged(report, 'STALE_REPORT')

    def test_e8_unsafe_dependencies_are_rejected(self):
        for dependency in ['../escape.h', '/tmp/escape.h', 'config.h;touch']:
            with self.subTest(dependency=dependency):
                self.assert_rejected_unchanged(self.report_with(self.missing(dependency)), 'UNSAFE_PATH')

    def test_e8_symlink_cannot_escape_project(self):
        outside = Path(self.tmp.name) / 'outside.h'
        outside.write_text('#define OUTSIDE 1\n')
        (self.p / 'escape.h').symlink_to(outside)
        commit(self.p, 'local link to external input')
        self.report = scan(self.p)
        self.assert_rejected_unchanged(self.report_with(self.missing('escape.h')), 'UNSAFE_PATH')
        self.assertEqual(outside.read_text(), '#define OUTSIDE 1\n')

    def test_e8_late_rejection_does_not_write_partial_patch(self):
        self.assert_rejected_unchanged(self.report_with(self.missing(), self.missing('absent.h')), 'MISSING_INPUT')

    def test_e9_duplicate_missing_edges_emit_one_edit(self):
        report = self.report_with(self.missing(), self.missing(), self.missing('./config.h'))
        snapshot = copy.deepcopy(report)
        before = (self.p / 'Makefile').read_bytes()
        diff, edits = patch(self.p, report)
        self.assertEqual(edits, [{'target': 'main.o', 'dependency': 'config.h', 'style': 'direct'}])
        self.assertIn('+main.o: main.c unused.h config.h\n', diff)
        self.assertEqual((self.p / 'Makefile').read_bytes(), before)
        self.assertEqual(report, snapshot)
        candidate = Path(self.tmp.name) / 'candidate.patch'
        candidate.write_text(diff)
        run(['git', 'apply', '--check', str(candidate)], self.p)

    def test_e9_already_declared_literal_is_noop(self):
        self.assertEqual(patch(self.p, self.report_with(self.missing('main.c'))), ('', []))

    def test_e9_dependencies_are_deduplicated_per_target(self):
        diff, edits = patch(self.p, self.report_with(self.missing(), self.missing(target='helper.o')))
        self.assertEqual([edit['target'] for edit in edits], ['main.o', 'helper.o'])
        self.assertIn('+main.o: main.c unused.h config.h\n', diff)
        self.assertIn('+helper.o: helper.c config.h\n', diff)

    def test_e9_already_declared_simple_variable_is_noop(self):
        p = Path(self.tmp.name) / 'macro'
        fixture(p, 'macro')
        report = scan(p)
        report['findings'] = [self.missing('unused.h')]
        self.assertEqual(patch(p, report), ('', []))

    def test_e9_recursive_variable_dependency_is_noop(self):
        makefile = self.p / 'Makefile'
        makefile.write_text('BASE = main.c unused.h\nDEPS = $(BASE)\n' + makefile.read_text().replace('main.o: main.c unused.h', 'main.o: $(DEPS)'))
        commit(self.p, 'nested dependency variable')
        report = scan(self.p)
        report['findings'] = [self.missing('main.c')]
        self.assertEqual(patch(self.p, report), ('', []))

    def test_e9_unresolved_variable_is_rejected(self):
        makefile = self.p / 'Makefile'
        makefile.write_text(makefile.read_text().replace('main.o: main.c unused.h', 'main.o: $(UNKNOWN)'))
        commit(self.p, 'unsupported variable')
        report = dict(self.report_with(self.missing()), commit=run(['git', 'rev-parse', 'HEAD'], self.p).strip())
        self.assert_rejected_unchanged(report, 'UNSUPPORTED_MACRO')


if __name__ == '__main__':
    unittest.main()
