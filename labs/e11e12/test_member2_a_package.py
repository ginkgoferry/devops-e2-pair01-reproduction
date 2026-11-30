"""Independent expectations for original A archive layout and configuration binding."""
import copy
import hashlib
import json
from pathlib import Path
import unittest
import consumer
import pipeline
import test_member2
import test_member2_handoff
import fetch_handoff


class ArchivedReportTests(unittest.TestCase):
    setUp=test_member2.ConsumerTests.setUp
    def archived(self):
        env=copy.deepcopy(self.env)
        (self.bundle/'incremental-report.json').unlink(missing_ok=True)
        folder=self.bundle/'C0';folder.mkdir(exist_ok=True)
        raw=self.data.copy();raw.update(profile='clib-e3-posix',configuration_id='clib-posix-default',execution_image_id='sha256:'+'a'*64)
        pipeline.save(folder/'incremental-report.json',raw)
        env.update(data=raw,execution_image_id=raw['execution_image_id'])
        env['artifacts']=[pipeline.artifact(folder/'incremental-report.json',self.bundle,env['job_id'])]
        return env
    def verify(self,env):
        p=self.bundle/'C0/incremental-check.json';pipeline.save(p,env)
        return consumer.verify_handoff(self.repo,self.sha,p,hashlib.sha256(p.read_bytes()).hexdigest(),self.bundle)
    def test_original_version_subdirectory_bytes_and_uri_preserved(self):
        env=self.archived();before=(self.bundle/'C0/incremental-report.json').read_bytes()
        got,raw=self.verify(env)
        self.assertEqual(got,env);self.assertEqual(raw,env['data']);self.assertEqual((self.bundle/'C0/incremental-report.json').read_bytes(),before)
        self.assertFalse((self.bundle/'incremental-report.json').exists())
    def test_other_version_payload_cannot_bind_even_if_content_matches(self):
        env=self.archived();folder=self.bundle/'C1';folder.mkdir()
        (folder/'incremental-report.json').write_bytes((self.bundle/'C0/incremental-report.json').read_bytes())
        env['artifacts']=[pipeline.artifact(folder/'incremental-report.json',self.bundle,env['job_id'])]
        with self.assertRaises(pipeline.Failure) as ctx:self.verify(env)
        self.assertEqual(ctx.exception.code,'SCHEMA_MISMATCH')
    def test_inner_image_mismatch_or_configuration_rejected_before_runtime(self):
        for key,value,code in [('execution_image_id','sha256:'+'b'*64,'IMAGE_MISMATCH'),('configuration_id','other','CONFIGURATION_MISMATCH')]:
            env=self.archived();env['data'][key]=value
            pipeline.save(self.bundle/'C0/incremental-report.json',env['data'])
            env['artifacts']=[pipeline.artifact(self.bundle/'C0/incremental-report.json',self.bundle,env['job_id'])]
            with self.assertRaises(pipeline.Failure) as ctx:self.verify(env)
            self.assertEqual(ctx.exception.code,code)
    def test_tampered_archived_artifact_rejected(self):
        env=self.archived();(self.bundle/'C0/incremental-report.json').write_text('{}')
        with self.assertRaises(pipeline.Failure) as ctx:self.verify(env)
        self.assertEqual(ctx.exception.code,'ARTIFACT_HASH_MISMATCH')
    def test_duplicate_artifact_references_rejected(self):
        env=self.archived();env['artifacts']*=2
        with self.assertRaises(pipeline.Failure) as ctx:self.verify(env)
        self.assertEqual(ctx.exception.code,'SCHEMA_MISMATCH')


class ArchivedHTTPDownloadTests(unittest.TestCase):
    setUp=test_member2.HTTPTests.setUp
    close=test_member2.HTTPTests.close
    request=test_member2.HTTPTests.request
    submit=test_member2.HTTPTests.submit
    producer=test_member2_handoff.HandoffDownloadTests.producer
    def test_download_nested_stage_and_sibling_payload_without_rewriting(self):
        job,folder=self.producer();nested=folder/'C0';nested.mkdir()
        raw=json.loads((folder/'incremental-report.json').read_text());pipeline.save(nested/'incremental-report.json',raw)
        envelope=json.loads((folder/'incremental-check.json').read_text())
        envelope['artifacts']=[pipeline.artifact(nested/'incremental-report.json',folder,job)]
        pipeline.save(nested/'incremental-check.json',envelope)
        result=json.loads((folder/'result.json').read_text())
        result['stages'][0]['artifact']=pipeline.artifact(nested/'incremental-check.json',folder,job)
        result['artifacts']=[pipeline.artifact(p,folder,job) for p in nested.iterdir()]
        pipeline.save(folder/'result.json',result)
        out=Path(self.tmp.name)/'nested-download'
        summary=fetch_handoff.fetch('http://%s:%s'%self.http.server_address,job,self.req['target'],out)
        self.assertEqual(summary['report_path'],'C0/incremental-check.json')
        for name in ('incremental-check.json','incremental-report.json'):
            self.assertEqual((out/'C0'/name).read_bytes(),(nested/name).read_bytes())
        self.assertFalse((out/'incremental-check.json').exists())

if __name__=='__main__':unittest.main()
