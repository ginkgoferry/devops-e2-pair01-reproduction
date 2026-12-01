"""Leader's independent E10 rejection expectation."""
from pathlib import Path
import tempfile
import unittest
from lab import fixture, commit, scan, patch, validate


class LeaderHeaderChange(unittest.TestCase):
    def test_successful_build_and_initial_output_do_not_hide_header_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            project = root / 'project'
            fixture(project)
            source = project / 'main.c'
            source.write_text(source.read_text().replace('VALUE+helper()', '1+helper()'))
            commit(project, 'program deliberately ignores VALUE but still includes config.h')
            candidate = root / 'candidate.patch'
            candidate.write_text(patch(project, scan(project))[0])
            before = {p.name: p.read_bytes() for p in project.iterdir() if p.is_file()}
            verdict = validate(project, candidate, root / 'validation')
            self.assertEqual(verdict['checks'], {'patch_applies': True, 'build': True, 'test': True,
                                                'header_change': False, 'no_missing': True})
            self.assertFalse(verdict['accepted'])
            self.assertTrue(verdict['rollback'])
            self.assertTrue(verdict['source_unchanged'])
            self.assertEqual(before, {p.name: p.read_bytes() for p in project.iterdir() if p.is_file()})


if __name__ == '__main__':
    unittest.main()
