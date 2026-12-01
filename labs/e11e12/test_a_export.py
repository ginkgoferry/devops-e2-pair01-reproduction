import hashlib,json,tempfile,unittest
from pathlib import Path
from a_export import export


class ExportContract(unittest.TestCase):
    def fixture(self,root):
        p=root/'C0';p.mkdir();payload=dict(schema_version='e8e10-1',profile='clib-e3-posix',configuration_id='clib-posix-default',commit='a'*40,execution_image_id='sha256:image',key={'image_id':'sha256:image'},findings=[])
        data=json.dumps(payload).encode();(p/'incremental-report.json').write_bytes(data)
        r=dict(schema_version='e11e12-1',kind='incremental-check',status='SUCCEEDED',commit='a'*40,job_id='job-a',trace_id='trace-a',execution_image_id='sha256:image',data=payload,
               artifacts=[dict(uri='artifact://job-a/C0/incremental-report.json',sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))])
        (p/'incremental-check.json').write_text(json.dumps(r));return r

    def test_root_binding_preserves_payload_and_provenance_without_rewriting_source(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);r=self.fixture(root);before=(root/'C0/incremental-check.json').read_bytes()
            proof=export(root,'C0',root/'export')
            result=json.loads((root/'export/incremental-check.json').read_bytes())
            self.assertEqual(result['artifacts'][0]['uri'],'artifact://job-a/incremental-report.json')
            self.assertEqual(result['data'],r['data']);self.assertEqual(result['job_id'],r['job_id']);self.assertEqual(result['trace_id'],r['trace_id'])
            self.assertEqual((root/'export/incremental-report.json').read_bytes(),(root/'C0/incremental-report.json').read_bytes())
            self.assertEqual((root/'C0/incremental-check.json').read_bytes(),before)
            self.assertEqual(proof['source_sha256'],hashlib.sha256(before).hexdigest())
            self.assertNotEqual(proof['source_sha256'],proof['exported_sha256'])
            with self.assertRaisesRegex(ValueError,'OUTPUT_EXISTS'):export(root,'C0',root/'export')

    def test_corruption_traversal_and_stale_payload_rejected_before_writes(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d);r=self.fixture(root)
            for kind in ['hash','traversal','stale']:
                current=json.loads(json.dumps(r))
                if kind=='hash':current['artifacts'][0]['sha256']='0'*64
                if kind=='traversal':current['artifacts'][0]['uri']='artifact://job-a/C0/../incremental-report.json'
                if kind=='stale':current['data']['commit']='b'*40
                (root/'C0/incremental-check.json').write_text(json.dumps(current))
                with self.assertRaises(ValueError):export(root,'C0',root/kind)
                self.assertFalse((root/kind).exists())
