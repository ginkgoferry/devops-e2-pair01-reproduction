import copy
from pathlib import Path
import tempfile
import unittest
import clib_consumer
from lab import commit
import subprocess

class ClibBAdapterTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.repo=Path(self.tmp.name)
        source=Path(__file__).resolve().parents[2]/'e3/repair/sample/Makefile.C0'
        (self.repo/'Makefile').write_bytes(source.read_bytes())
        for name in ('src/common/clib-settings.c','src/version.h'):
            p=self.repo/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text('/* fixed input */\n')
        subprocess.run(['git','init','-b','main'],cwd=self.repo,check=True,capture_output=True)
        subprocess.run(['git','config','user.name','ClibTest'],cwd=self.repo,check=True)
        subprocess.run(['git','config','user.email','test@localhost'],cwd=self.repo,check=True)
        self.sha=commit(self.repo,'fixed rule fixture')
    def report(self):return {'commit':self.sha,'findings':[{'type':'MISSING','target':'clib-configure','dependency':'src/common/clib-settings.c'}]}
    def test_original_macro_repair_matches_reviewed_upstream_patch(self):
        before=(self.repo/'Makefile').read_bytes();diff,edits=clib_consumer.patch(self.repo,self.report())
        patchfile=self.repo/'candidate.patch';patchfile.write_text(diff)
        subprocess.run(['git','apply',str(patchfile)],cwd=self.repo,check=True)
        expected=Path(__file__).resolve().parents[2]/'e3/repair/sample/Makefile.C1-reference'
        self.assertEqual((self.repo/'Makefile').read_bytes(),expected.read_bytes())
        self.assertEqual(edits[0]['addition'],'$(COMMON_SRC)');self.assertNotEqual(before,expected.read_bytes())
    def test_header_added_to_original_rule_without_recipe_or_rd_removal(self):
        r=self.report();r['findings'] += [{'type':'MISSING','target':'clib-configure','dependency':'src/version.h'}, {'type':'REDUNDANT','target':'clib-configure','dependency':'src/unused.c'}]
        before=(self.repo/'Makefile').read_bytes();diff,edits=clib_consumer.patch(self.repo,r)
        self.assertIn('+$(BINS): $(SRC) $(COMMON_SRC) $(MAKEFILES) $(OBJS) src/version.h',diff)
        self.assertEqual(before,(self.repo/'Makefile').read_bytes());self.assertEqual(len(edits),2)
        self.assertNotIn('\n-\t',diff)
    def test_unsafe_missing_or_unsupported_dependency_never_changes_sources(self):
        before=(self.repo/'Makefile').read_bytes()
        for target,dep in [('clib-configure','../escape'),('clib-configure','/etc/passwd'),('clib-configure','missing.h'),('other','src/version.h')]:
            r=self.report();r['findings'][0].update(target=target,dependency=dep)
            with self.assertRaises(ValueError):clib_consumer.patch(self.repo,r)
            self.assertEqual(before,(self.repo/'Makefile').read_bytes())
    def test_no_missing_and_old_commit_do_not_generate_a_candidate(self):
        r=self.report();r['findings']=[];self.assertEqual(clib_consumer.patch(self.repo,r),('',[]))
        r=self.report();r['commit']='0'*40
        with self.assertRaisesRegex(ValueError,'STALE_REPORT'):clib_consumer.patch(self.repo,r)

if __name__=='__main__':unittest.main()
