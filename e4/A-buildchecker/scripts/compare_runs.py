"""Compare evidence from two E4 runs; identity confirmation is separate."""
import argparse
import hashlib
import json
from pathlib import Path

def compare(first,second):
    a,b=Path(first),Path(second)
    def read(root,name):
        return json.loads((root/name).read_text(encoding='utf8'))
    sa,sb=read(a,'source.json'),read(b,'source.json')
    ea,eb=read(a,'env.json'),read(b,'env.json')
    ma,mb=read(a,'smoke.json'),read(b,'smoke.json')
    pa,pb=read(a,'runtime-policy.json'),read(b,'runtime-policy.json')
    checks={'same_base_sha':sa['commit']==sb['commit'],
            'same_changed_inputs':sa['changed_inputs']==sb['changed_inputs'],
            'same_resource_policy':ea['resource_policy']==eb['resource_policy'],
            'same_toolchain':(a/'toolchain.lock').read_bytes()==(b/'toolchain.lock').read_bytes(),
            'same_smoke':ma['passed'] and mb['passed'] and ma['app_output']==mb['app_output']=='1',
            'same_runtime_policy':pa==pb and pa['passed'],
            'both_positive_controls':read(a,'secret-selftest.json')['passed'] and read(b,'secret-selftest.json')['passed'],
            'both_complete':read(a,'summary.json')['status'].startswith('PASS') and read(b,'summary.json')['status'].startswith('PASS')}
    scope='LOCAL_ONLY' if 'LOCAL_ONLY' in [ea.get('verification_scope'),eb.get('verification_scope')] else 'COURSE_SERVER'
    return {'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,
            'verification_scope':scope,'independent_member_acceptance':'PENDING_CONFIRMATION',
            'note':'Different directories do not establish that two members independently ran the experiment.'}

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('first');p.add_argument('second');a=p.parse_args()
    result=compare(a.first,a.second)
    print(json.dumps(result,indent=2))
    raise SystemExit(result['status']!='PASS')
