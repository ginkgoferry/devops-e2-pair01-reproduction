"""Five-stage clib integration using the delivered A detector in DRAFT's image."""
import hashlib
import json
from pathlib import Path
import subprocess
import uuid
from pipeline import ROOT, Failure, artifact, save, command


def verify_original(request, repo):
    from consumer import verify_handoff
    manifest = Path(request['a_handoff']).resolve()
    root = manifest.parent
    data = json.loads(manifest.read_text())
    verified = []
    for entry in data['reports']:
        report = (root / entry['report']).resolve()
        if not report.is_relative_to(root):
            raise Failure('UNSAFE_ARTIFACT', 'Original report must stay in the handoff')
        envelope, payload = verify_handoff(repo, entry['commit'], report, entry['sha256'],
                                           root / 'work/a-clib-02/evidence')
        if (envelope.get('execution_image_id') != entry['execution_image_id'] or
                payload.get('execution_image_id') != entry['execution_image_id'] or
                payload.get('configuration_id') != request['configuration_id']):
            raise Failure('IMAGE_MISMATCH', 'Original A image/configuration identity mismatch')
        verified.append(dict(label=entry['label'], commit=entry['commit'], sha256=entry['sha256'],
                             job_id=envelope['job_id'], trace_id=envelope['trace_id'],
                             execution_image_id=entry['execution_image_id']))
    if not {request['base'], request['target']} <= {r['commit'] for r in verified}:
        raise Failure('STALE_REPORT', 'Requested versions absent from original A handoff')
    return {'verified': True, 'reports': verified,
            'manifest_sha256': hashlib.sha256(manifest.read_bytes()).hexdigest(),
            'same_image_reexecution': 'A detection module rerun in this job DRAFT image; original bytes retained'}


def execute(request, out, job_id=None):
    """Compatibility entry; use the shared, live-tested pipeline implementation."""
    from pipeline import execute as canonical_execute
    return canonical_execute(request, out, job_id)
