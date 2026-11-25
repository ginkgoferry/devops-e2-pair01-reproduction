import difflib
from pathlib import Path
import tempfile
import unittest
from lab import fixture,scan,patch,validate

class Member2E10(unittest.TestCase):
    def test_compile_failure_rejects_without_changing_sources(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'repo';fixture(p)
            original=(p/'Makefile').read_text();bad=original.replace('gcc $(CFLAGS)','gcc -invalid-member2-option')
            candidate=root/'bad.patch';candidate.write_text(''.join(difflib.unified_diff(original.splitlines(True),bad.splitlines(True),fromfile='a/Makefile',tofile='b/Makefile')))
            before={x.name:x.read_bytes() for x in p.iterdir() if x.is_file()}
            r=validate(p,candidate,root/'evidence')
            self.assertFalse(r['accepted']);self.assertTrue(r['checks']['patch_applies']);self.assertNotIn('build',r['checks'])
            self.assertIn('COMMAND_FAILED',r['error']);self.assertTrue(r['rollback']);self.assertTrue(r['source_unchanged'])
            self.assertEqual(before,{x.name:x.read_bytes() for x in p.iterdir() if x.is_file()})
    def test_wrong_output_then_accept_then_bad_patch_preserves_accepted_bytes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);p=root/'repo';fixture(p);candidate=root/'candidate.patch';candidate.write_text(patch(p,scan(p))[0])
            before=(p/'Makefile').read_bytes();r=validate(p,candidate,root/'wrong-output',True)
            self.assertFalse(r['checks']['test']);self.assertFalse(r['accepted']);self.assertTrue(r['rollback']);self.assertEqual(before,(p/'Makefile').read_bytes())
            accepted=validate(p,candidate,root/'accept');self.assertTrue(accepted['accepted']);self.assertEqual(len(accepted['checks']),5)
            before=(p/'Makefile').read_bytes();candidate.write_text('bad patch\n');r=validate(p,candidate,root/'bad-patch')
            self.assertFalse(r['accepted']);self.assertTrue(r['rollback']);self.assertTrue(r['source_unchanged']);self.assertEqual(before,(p/'Makefile').read_bytes())

if __name__=='__main__':unittest.main()
