"""Leader integration boundaries: original history, dispatch and transactional failure."""
import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import clib_pipeline
import pipeline
import server

C0='29b81162e796c6efa45d2ad42db8b191a04f771f'


class LeaderClibPipelineTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name);self.repo=self.root/'repo';self.repo.mkdir()
        (self.repo/'Makefile').write_bytes(b'original source\n')
        self.broken=self.root/'broken';self.broken.write_text('FROM python:3.13-slim\n')
        self.fixed=self.root/'fixed.json'
        self.env={'schema_version':'e11e12-1','kind':'fixed-md','status':'SUCCEEDED','commit':C0,
            'source_report':{'job_id':'sample-a-job','trace_id':'sample-a-trace','uri':'artifact://sample-a-job/incremental-check.json','sha256':'b'*64},
            'data':{'schema_version':'e8e10-1','profile':'clib-e3-posix','commit':C0,'findings':[
                {'type':'MISSING','target':'clib-configure','dependency':'src/version.h'}]}}
        pipeline.save(self.fixed,self.env)
        self.req={'mode':'e11-b','profile':'clib-e3-posix','repo':str(self.repo),'base':C0,'target':C0,
            'candidate':str(self.root/'candidate'),'broken_dockerfile':str(self.broken),'fixed_report':str(self.fixed),
            'fixed_report_sha256':hashlib.sha256(self.fixed.read_bytes()).hexdigest()}

    def test_clib_e12_cannot_substitute_b_target_recheck_for_a_detection(self):
        req=dict(self.req,mode='e12')
        with patch.object(clib_pipeline, 'A_DETECTOR', self.root/'missing-a.py'), patch('draft_adapter.build') as build:
            result=pipeline.execute(req,self.root/'out')
        self.assertEqual(result['error']['code'],'A_ADAPTER_REQUIRED')
        self.assertEqual(result['stages'],[]);build.assert_not_called()
        self.assertEqual((self.repo/'Makefile').read_bytes(),b'original source\n')

    def test_wrong_profile_or_stale_fixed_report_rejected_before_docker(self):
        for mutation,code in [('profile','SCHEMA_MISMATCH'),('commit','STALE_REPORT')]:
            env=copy.deepcopy(self.env);env['data'][mutation]='wrong';pipeline.save(self.fixed,env)
            with patch('draft_adapter.build') as build:
                result=pipeline.execute(self.req,self.root/('out-'+mutation))
            self.assertEqual(result['error']['code'],code);build.assert_not_called()

    def test_original_clib_commit_is_required_not_branch_name(self):
        for revision in ('main','0'*40):
            with self.assertRaises(pipeline.Failure) as ctx:clib_pipeline.check_request(dict(self.req,target=revision))
            self.assertEqual(ctx.exception.code,'INVALID_REQUEST')

    def test_draft_overlay_does_not_modify_upstream_files_or_history(self):
        (self.repo/'.git').mkdir();(self.repo/'.git/HEAD').write_text(C0+'\n')
        out=self.root/'context';clib_pipeline.build_context(self.repo,self.broken,out)
        self.assertFalse((self.repo/'Dockerfile.broken').exists())
        self.assertEqual((self.repo/'.git/HEAD').read_text(),C0+'\n')
        self.assertEqual((self.repo/'Makefile').read_bytes(),b'original source\n')
        self.assertEqual((out/'Dockerfile.broken').read_bytes(),self.broken.read_bytes())
        self.assertFalse((out/'.git').exists())

    def test_recheck_failure_restores_accepted_working_copy(self):
        def snapshot(repo,revision,dest,logs):
            dest.mkdir();(dest/'Makefile').write_bytes(b'original source\n')
            (dest/'.git').mkdir();(dest/'.git/HEAD').write_text(C0+'\n');return C0
        def operation(name,data):
            if name=='clib-patch':return {'diff':'candidate patch','edits':[{'style':'macro'}]}
            if name=='clib-validate':
                (Path(data['project'])/'Makefile').write_bytes(b'accepted but recheck fails\n')
                return {'accepted':True}
            if name=='clib-full':return {'findings':[{'type':'MISSING','target':'clib-configure','dependency':'src/version.h'}]}
            raise AssertionError(name)
        def build(project,candidate,out,expected,timeout):
            report={'status':'SUCCEEDED','attempts':[{'image_id':'sha256:'+'a'*64}]}
            pipeline.save(out/'result.json',report)
            return report
        with patch.object(clib_pipeline,'snapshot',side_effect=snapshot), \
             patch('draft_adapter.build',side_effect=build), \
             patch('image_runtime.ImageRuntime') as runtime:
            runtime.return_value.image_id='sha256:'+'a'*64;runtime.return_value.toolchain={}
            runtime.return_value.run.side_effect=operation
            result=pipeline.execute(self.req,self.root/'out')
        self.assertEqual(result['error']['code'],'RECHECK_FAILED',result)
        self.assertEqual((self.root/'out/target-project/Makefile').read_bytes(),b'original source\n')
        self.assertEqual((self.repo/'Makefile').read_bytes(),b'original source\n')
        self.assertNotIn('recheck',[s['name'] for s in result['stages']])

    def test_api_rejects_unknown_profile_and_outside_draft_overlay(self):
        store=server.Store(self.root/'jobs');self.addCleanup(store.pool.shutdown)
        base=dict(self.req,repo=str(pipeline.ROOT/'data/clib'),candidate=str(pipeline.ROOT/'data/candidate'),
                  fixed_report=str(pipeline.ROOT/'data/fixed'),broken_dockerfile=str(pipeline.ROOT/'data/broken'))
        with self.assertRaisesRegex(ValueError,'profile'):store.submit(dict(base,profile='unknown'),'bad-profile')
        with self.assertRaisesRegex(ValueError,'under /course/data'):store.submit(dict(base,broken_dockerfile='/tmp/broken'),'bad-path')


if __name__=='__main__':
    unittest.main()
