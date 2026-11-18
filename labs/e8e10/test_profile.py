import json, tempfile, unittest
from pathlib import Path
from lab import fixture,scan,patch,commit

class ProfileTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'sample';fixture(self.p)

    def test_independent_known_edges(self):
        r=scan(self.p)
        self.assertEqual(r['actual']['main.o'],['config.h','main.c'])
        self.assertEqual({(f['type'],f['dependency']) for f in r['findings']},{('MISSING','config.h'),('REDUNDANT','unused.h')})

    def test_unchanged_reuses_both_targets(self):
        r=scan(self.p,scan(self.p));self.assertEqual(r['reused'],['main.o','helper.o']);self.assertEqual(r['refreshed'],[])

    def test_include_added_invalidates_cache(self):
        old=scan(self.p)
        (self.p/'main.c').write_text('#include "extra.h"\n'+(self.p/'main.c').read_text());commit(self.p,'new include')
        r=scan(self.p,old)
        self.assertIn(['MISSING','main.o','extra.h'],r['added']);self.assertEqual(len(r['refreshed']),2)

    def test_patch_preserves_redundant_dependency(self):
        r=scan(self.p);diff,plan=patch(self.p,r)
        self.assertIn('+main.o: main.c unused.h config.h',diff)
        self.assertNotIn('-\tgcc',diff)
        self.assertNotIn('config.h',(self.p/'Makefile').read_text())

    def test_old_report_rejected(self):
        r=scan(self.p);r['commit']='0'*40
        with self.assertRaisesRegex(ValueError,'STALE_REPORT'):patch(self.p,r)

    def test_unsafe_dependency_rejected(self):
        r=scan(self.p);r['findings']=[{'type':'MISSING','target':'main.o','dependency':'../outside.h'}]
        with self.assertRaisesRegex(ValueError,'UNSAFE_PATH'):patch(self.p,r)

    def test_unsupported_configuration_rejected(self):
        (self.p/'Makefile').write_text((self.p/'Makefile').read_text().replace('-O0','-include unknown.h'))
        with self.assertRaisesRegex(ValueError,'UNSUPPORTED_FLAGS'):scan(self.p)

class ACache241250087Tests(unittest.TestCase):
    """Independent A-track cache expectations, beyond the teaching examples."""
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        self.p=Path(self.tmp.name)/'sample';fixture(self.p)

    def test_nested_existing_header_directive_invalidates_history(self):
        include=self.p/'include';include.mkdir()
        (include/'bridge.h').write_text('/* no include yet */\n')
        (include/'leaf.h').write_text('#define LEAF 0\n')
        f=self.p/'config.h';f.write_text('#include "include/bridge.h"\n'+f.read_text())
        commit(self.p,'nested initial inputs')
        old=scan(self.p)
        (include/'bridge.h').write_text('#include "leaf.h"\n')
        commit(self.p,'change existing nested header directive')
        current=scan(self.p,old)
        self.assertEqual(current['refreshed'],['main.o','helper.o'])
        self.assertEqual(current['reused'],[])
        self.assertEqual(current['actual']['main.o'],
                         ['config.h','include/bridge.h','include/leaf.h','main.c'])
        self.assertEqual(current['added'],[['MISSING','main.o','include/leaf.h']])

    def test_removed_include_resolves_only_the_missing_edge(self):
        old=scan(self.p)
        f=self.p/'main.c'
        f.write_text(f.read_text().replace('#include "config.h"','#define VALUE 1'))
        commit(self.p,'remove include while keeping source buildable')
        current=scan(self.p,old)
        self.assertEqual(current['actual']['main.o'],['main.c'])
        self.assertEqual(current['resolved'],[['MISSING','main.o','config.h']])
        self.assertEqual(current['findings'],[
            {'type':'REDUNDANT','target':'main.o','dependency':'unused.h'}])

    def test_configuration_identity_change_refreshes_both_targets(self):
        old=scan(self.p)
        f=self.p/'Makefile';f.write_text(f.read_text().replace('-O0','-O1'))
        commit(self.p,'change compile configuration')
        current=scan(self.p,old)
        self.assertEqual(current['refreshed'],['main.o','helper.o'])
        self.assertEqual(current['reused'],[])
        self.assertEqual(current['key']['flags'],'-O1')
        self.assertEqual(current['actual'],old['actual'])
        self.assertEqual(current['added'],[])
        self.assertEqual(current['resolved'],[])

    def test_declaration_only_change_reuses_actual_and_resolves_md(self):
        old=scan(self.p)
        f=self.p/'Makefile'
        f.write_text(f.read_text().replace('main.c unused.h','main.c unused.h config.h'))
        commit(self.p,'repair declaration only')
        current=scan(self.p,old)
        self.assertEqual(current['reused'],['main.o','helper.o'])
        self.assertEqual(current['refreshed'],[])
        self.assertEqual(current['actual'],old['actual'])
        self.assertEqual(current['resolved'],[['MISSING','main.o','config.h']])
        self.assertEqual(current['findings'],[
            {'type':'REDUNDANT','target':'main.o','dependency':'unused.h'}])

if __name__=='__main__':unittest.main()
