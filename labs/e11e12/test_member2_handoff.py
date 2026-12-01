import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import fetch_handoff
import pipeline
import test_member2

class HandoffDownloadTests(unittest.TestCase):
    setUp=test_member2.HTTPTests.setUp
    close=test_member2.HTTPTests.close
    request=test_member2.HTTPTests.request
    submit=test_member2.HTTPTests.submit
    def producer(self):
        with patch.object(self.store.pool,'submit'):
            job=json.loads(self.submit()[1])['job_id']
        out=self.store.root/job/'evidence';out.mkdir()
        raw={'schema_version':'e8e10-1','commit':self.req['target'],'findings':[]}
        pipeline.save(out/'incremental-report.json',raw)
        env={'schema_version':'e11e12-1','kind':'incremental-check','job_id':job,'trace_id':'trace-a',
             'status':'SUCCEEDED','commit':self.req['target'],'data':raw,
             'artifacts':[pipeline.artifact(out/'incremental-report.json',out,job)]}
        pipeline.save(out/'incremental-check.json',env)
        result={'status':'SUCCEEDED','job_id':job,'trace_id':'trace-a','target_commit':self.req['target'],
                'stages':[{'name':'incremental-check','artifact':pipeline.artifact(out/'incremental-check.json',out,job)}],
                'artifacts':[pipeline.artifact(p,out,job) for p in out.iterdir() if p.is_file()]}
        pipeline.save(out/'result.json',result)
        return job,out
    def test_download_actual_http_envelope_and_all_references(self):
        job,producer=self.producer();out=Path(self.tmp.name)/'download'
        result=fetch_handoff.fetch('http://%s:%s'%self.http.server_address,job,self.req['target'],out)
        self.assertEqual(result['status'],'DOWNLOADED')
        for name in ('incremental-check.json','incremental-report.json'):
            self.assertEqual((out/name).read_bytes(),(producer/name).read_bytes())
        self.assertEqual(result['report_sha256'],hashlib.sha256((out/'incremental-check.json').read_bytes()).hexdigest())
    def test_reject_wrong_target_before_downloading_report(self):
        job,_=self.producer();out=Path(self.tmp.name)/'stale'
        with self.assertRaises(pipeline.Failure) as ctx:
            fetch_handoff.fetch('http://%s:%s'%self.http.server_address,job,'c'*40,out)
        self.assertEqual(ctx.exception.code,'STALE_REPORT');self.assertFalse((out/'incremental-check.json').exists())
    def test_failed_producer_rejected_even_with_successful_stage(self):
        job,producer=self.producer();manifest=json.loads((producer/'result.json').read_text());manifest['status']='FAILED';pipeline.save(producer/'result.json',manifest)
        out=Path(self.tmp.name)/'failed-upstream'
        with self.assertRaises(pipeline.Failure) as ctx:
            fetch_handoff.fetch('http://%s:%s'%self.http.server_address,job,self.req['target'],out)
        self.assertEqual(ctx.exception.code,'UPSTREAM_FAILED');self.assertFalse((out/'incremental-check.json').exists())
    def test_reject_cross_job_traversal_and_invalid_hash_references(self):
        for uri in ('artifact://job-other/x','artifact://job-a/../x','artifact://job-a/x?q=1'):
            with self.assertRaises(pipeline.Failure):fetch_handoff.relative_ref({'uri':uri,'sha256':'a'*64,'bytes':1},'job-a')
        with self.assertRaises(pipeline.Failure):fetch_handoff.relative_ref({'uri':'artifact://job-a/x','sha256':'bad','bytes':True},'job-a')
    def test_existing_output_preserved(self):
        out=Path(self.tmp.name)/'keep';out.mkdir();(out/'keep').write_text('keep')
        with self.assertRaises(pipeline.Failure):fetch_handoff.fetch('http://localhost','job-a','a'*40,out)
        self.assertEqual((out/'keep').read_text(),'keep')

if __name__=='__main__':unittest.main()
