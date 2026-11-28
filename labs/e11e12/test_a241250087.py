import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import pipeline
import a_clib


class AContracts(unittest.TestCase):
    def test_projection_retains_all_target_evidence_but_only_repairs_clib(self):
        original={'actual':{'clib-configure':['src/common/clib-settings.c'],'x.o':['x.c']},
                  'declared':{'clib-configure':['src/clib-configure.c']},
                  'findings':[{'type':'MISSING','target':'x.o','dependency':'x.h'},
                              {'type':'MISSING','target':'clib-configure','dependency':'src/common/clib-settings.c'}]}
        selected=a_clib.projected(original)
        self.assertEqual(len(selected['findings']),1);self.assertEqual(len(original['findings']),2)
        self.assertEqual(list(selected['actual']),['clib-configure'])

    def test_same_tree_reuses_without_dynamic_build(self):
        old=dict(key={'files':{'a':'hash'}},actual={'clib-configure':['a']},declared={},findings=[])
        with tempfile.TemporaryDirectory() as d,patch.object(a_clib,'cache_key',return_value=old['key']),patch.object(a_clib,'git',return_value='a'*40),patch.dict(a_clib.os.environ,{'A_EXECUTION_IMAGE_ID':'sha256:test'}):
            r=a_clib.collect(Path(d),Path(d)/'out',old)
        self.assertEqual(r['reused'],['clib-configure']);self.assertEqual(r['refreshed'],[])

    def test_depfile_exception_is_opt_in_and_rejects_unrelated_outputs(self):
        path=a_clib.ROOT/'labs/e11e12/environment/services/buildchecker/buildchecker/fullcheck.py'
        spec=importlib.util.spec_from_file_location('a_detector_test',path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            (p/'t.1').write_text('execve("/usr/bin/make", ["make"], 0) = 0\nclone(child_stack=NULL, flags=SIGCHLD) = 2\n')
            (p/'t.2').write_text('execve("/usr/bin/gcc", ["gcc"], 0) = 0\nopenat(AT_FDCWD, "x.c", O_RDONLY) = 3\nopenat(AT_FDCWD, "x.o", O_WRONLY|O_CREAT) = 4\nopenat(AT_FDCWD, "x.d", O_WRONLY|O_CREAT) = 5\n')
            with self.assertRaises(m.Unsupported):m.execution_graph(p,'/p')
            actual,_=m.execution_graph(p,'/p',True)
            self.assertEqual(set(actual),{'x.o'});self.assertEqual(set(actual['x.o']['dependencies']),{'x.c'})
            (p/'t.2').write_text((p/'t.2').read_text().replace('x.d','other.bin'))
            with self.assertRaises(m.Unsupported):m.execution_graph(p,'/p',True)

    def test_stale_and_wrong_kind_are_rejected(self):
        report=dict(schema_version='e11e12-1',commit='a'*40,kind='incremental-check',status='SUCCEEDED')
        with self.assertRaises(pipeline.Failure):pipeline.check_envelope(report,'b'*40,'incremental-check')
        with self.assertRaises(pipeline.Failure):pipeline.check_envelope(report,'a'*40,'fixed-md')
