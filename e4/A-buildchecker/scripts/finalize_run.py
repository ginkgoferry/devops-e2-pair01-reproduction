"""Write a verifiable summary after every make all stage succeeds."""
import hashlib
import json
from pathlib import Path
import sys

run=Path(sys.argv[1])
env=json.loads((run/'env.json').read_text())
smoke=json.loads((run/'smoke.json').read_text())
policy=json.loads((run/'runtime-policy.json').read_text())
selftest=json.loads((run/'secret-selftest.json').read_text())
assert smoke['passed'] and policy['passed'] and selftest['passed']
adapted=env.get('resource_policy',{}).get('adapted',False)
status='PASS_LOCAL' if env.get('verification_scope')=='LOCAL_ONLY' else ('PASS_ADAPTED' if adapted else 'PASS')
result={'status':status,
        'course_resource_acceptance':'PENDING_APPROVAL' if adapted else 'DEFAULT_RESOURCE_CHECK_PASSED',
        'scope':env.get('verification_scope','COURSE_SERVER'),
        'source':json.loads((run/'source.json').read_text()),
        'smoke_passed':smoke['passed'],'runtime_policy_passed':policy['passed'],
        'secret_selftest_passed':selftest['passed'],
        'independent_member_rerun':'PENDING'}
(run/'summary.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(run.iterdir()) if p.is_file() and p.name!='sha256.json'}
(run/'sha256.json').write_text(json.dumps(hashes,indent=2)+'\n')
