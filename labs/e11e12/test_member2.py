import copy
import hashlib
import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch
import pipeline
import consumer
import server
from lab import fixture, scan, run


class ConsumerTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.repo=self.root/'repo';fixture(self.repo);self.sha=run(['git','rev-parse','HEAD'],self.repo).strip()
        self.bundle=self.root/'bundle';self.bundle.mkdir();self.data=scan(self.repo)
        pipeline.save(self.bundle/'incremental-report.json',self.data)
        self.env={'schema_version':'e11e12-1','kind':'incremental-check','status':'SUCCEEDED','commit':self.sha,'job_id':'job-a','trace_id':'trace-a','data':self.data,'artifacts':[pipeline.artifact(self.bundle/'incremental-report.json',self.bundle,'job-a')]}
    def consume(self, env=None, digest=None):
        report=self.root/'report.json';pipeline.save(report,env or self.env)
        return consumer.consume(self.repo,self.sha,report,digest or hashlib.sha256(report.read_bytes()).hexdigest(),self.bundle,self.root/'out')
    def test_real_report_repairs_only_clone(self):
        before=(self.repo/'Makefile').read_bytes();r=self.consume()
        self.assertEqual(r['status'],'SUCCEEDED');self.assertEqual((self.repo/'Makefile').read_bytes(),before)
        self.assertEqual(run(['git','status','--porcelain'],self.repo),'')
    def test_reject_all_contract_faults_without_output_or_source_write(self):
        before={p.name:p.read_bytes() for p in self.repo.iterdir() if p.is_file()}
        for field,value,code in [('schema_version','old','SCHEMA_MISMATCH'),('kind','fixed-md','ARTIFACT_TYPE_MISMATCH'),('status','FAILED','UPSTREAM_FAILED'),('commit','0'*40,'STALE_REPORT')]:
            with self.subTest(field=field):
                env=copy.deepcopy(self.env);env[field]=value
                with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
                self.assertEqual(ctx.exception.code,code)
        env=copy.deepcopy(self.env);env['data']['commit']='0'*40
        with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
        self.assertEqual(ctx.exception.code,'STALE_REPORT')
        self.assertFalse((self.root/'out').exists());self.assertEqual(before,{p.name:p.read_bytes() for p in self.repo.iterdir() if p.is_file()})
    def test_reject_tampered_envelope(self):
        with self.assertRaises(pipeline.Failure) as ctx:self.consume(digest='0'*64)
        self.assertEqual(ctx.exception.code,'ARTIFACT_HASH_MISMATCH')
    def test_reject_tampered_artifact(self):
        (self.bundle/'incremental-report.json').write_text('{}')
        with self.assertRaises(pipeline.Failure) as ctx:self.consume()
        self.assertEqual(ctx.exception.code,'ARTIFACT_HASH_MISMATCH');self.assertFalse((self.root/'out').exists())
    def test_reject_cross_job_and_traversal(self):
        for uri in ('artifact://job-other/incremental-report.json','artifact://job-a/../report.json'):
            env=copy.deepcopy(self.env);env['artifacts'][0]['uri']=uri
            with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
            self.assertEqual(ctx.exception.code,'UNSAFE_ARTIFACT')
    def test_reject_data_not_bound_to_transferred_bytes(self):
        env=copy.deepcopy(self.env);env['data']['findings']=[]
        with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
        self.assertEqual(ctx.exception.code,'ARTIFACT_HASH_MISMATCH')


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.store=server.Store(Path(self.tmp.name));self.http=server.create_server(port=0,store=self.store)
        self.thread=threading.Thread(target=self.http.serve_forever);self.thread.start()
        self.addCleanup(self.close)
        self.req={'mode':'e12','repo':str(pipeline.ROOT/'data/repo'),'base':'a'*40,'target':'b'*40,'candidate':str(pipeline.ROOT/'data/candidate')}
    def close(self):
        self.http.shutdown();self.thread.join();self.http.server_close();self.store.pool.shutdown()
    def request(self,method,path,body=None):
        c=http.client.HTTPConnection(*self.http.server_address,timeout=5)
        c.request(method,path,body=json.dumps(body) if body is not None else None,headers={'Content-Type':'application/json'})
        r=c.getresponse();data=r.read();headers=dict(r.getheaders());c.close();return r.status,data,headers
    def submit(self,key='k',request=None):return self.request('POST','/v1/jobs',{'idempotency_key':key,'input':request or self.req})
    def test_http_idempotency_conflict_and_not_ready(self):
        with patch.object(self.store.pool,'submit') as submit:
            code,data,_=self.submit();self.assertEqual(code,202);jid=json.loads(data)['job_id']
            self.assertEqual(json.loads(self.submit()[1])['job_id'],jid);self.assertEqual(submit.call_count,1)
            self.assertEqual(self.submit(request=dict(self.req,target='c'*40))[0],409)
            self.assertEqual(self.request('GET',f'/v1/jobs/{jid}/artifacts')[0],409)
    def test_malformed_requests_return_400_and_server_survives(self):
        for body in ([],None,{}, {'input':[], 'idempotency_key':'x'}):
            self.assertEqual(self.request('POST','/v1/jobs',body)[0],400)
        for field,value in [('repo',123),('repo','/tmp/outside'),('target',[]),('build_timeout',True),('build_timeout',-1),('expected_output',1),('candidate',None)]:
            self.assertEqual(self.submit(request=dict(self.req,**{field:value}))[0],400)
        self.assertEqual(self.request('GET','/health')[0],200)
    def test_manifest_download_hash_and_boundaries(self):
        with patch.object(self.store.pool,'submit'):
            jid=json.loads(self.submit()[1])['job_id']
        out=self.store.root/jid/'evidence';out.mkdir();p=out/'candidate.patch';p.write_bytes(b'patch\n')
        pipeline.save(out/'result.json',{'artifacts':[pipeline.artifact(p,out,jid)]})
        code,data,headers=self.request('GET',f'/v1/jobs/{jid}/files/candidate.patch')
        self.assertEqual(code,200);self.assertEqual(hashlib.sha256(data).hexdigest(),headers['X-Content-SHA256'])
        for path in ('../state.json','%2e%2e/state.json','.git/config','result.json','missing'):
            self.assertEqual(self.request('GET',f'/v1/jobs/{jid}/files/{path}')[0],404)
        p.write_bytes(b'tampered');self.assertEqual(self.request('GET',f'/v1/jobs/{jid}/files/candidate.patch')[0],409)
        self.assertEqual(self.request('GET','/v1/jobs/job-unknown')[0],404)
    def test_restart_preserves_completed_and_marks_unfinished(self):
        with patch.object(self.store.pool,'submit'):
            done=json.loads(self.submit('done')[1]);pending=json.loads(self.submit('pending')[1])
        done['status']='SUCCEEDED';pipeline.save(self.store.root/done['job_id']/'state.json',done)
        restored=server.Store(self.store.root)
        try:
            self.assertEqual(restored.jobs[done['job_id']]['status'],'SUCCEEDED')
            self.assertEqual(restored.jobs[pending['job_id']]['error']['code'],'SERVER_RESTARTED')
            with patch.object(restored.pool,'submit') as submit:
                self.assertEqual(restored.submit(self.req,'done')['job_id'],done['job_id']);submit.assert_not_called()
        finally:restored.pool.shutdown()

if __name__=='__main__':unittest.main()

class ContinuedConsumerTests(unittest.TestCase):
    setUp = ConsumerTests.setUp
    consume = ConsumerTests.consume
    def test_reject_uri_query_fragment_and_double_slash(self):
        for uri in ('artifact://job-a/incremental-report.json?x=1','artifact://job-a/incremental-report.json#x','artifact://job-a//incremental-report.json'):
            env=copy.deepcopy(self.env);env['artifacts'][0]['uri']=uri
            with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
            self.assertEqual(ctx.exception.code,'UNSAFE_ARTIFACT')
        self.assertFalse((self.root/'out').exists())
    def test_declared_image_cannot_silently_use_host_validation(self):
        env=copy.deepcopy(self.env);env['execution_image_id']='sha256:'+'a'*64
        with patch('image_runtime.ImageRuntime',side_effect=pipeline.Failure('PROBE_STOP','runtime selected')) as runtime:
            with self.assertRaises(pipeline.Failure) as ctx:self.consume(env)
        self.assertEqual(ctx.exception.code,'PROBE_STOP')
        self.assertEqual(runtime.call_args.args[0],env['execution_image_id'])
        self.assertFalse((self.root/'out').exists())
