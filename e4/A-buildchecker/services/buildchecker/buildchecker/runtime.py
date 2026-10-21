"""Verify effective Compose runtime constraints inside the service."""
import json
import os
from pathlib import Path

def inspect_policy():
    cgroup=Path('/sys/fs/cgroup')
    status=Path('/proc/self/status').read_text()
    fields=dict(line.split(':',1) for line in status.splitlines() if ':' in line)
    cpu=(cgroup/'cpu.max').read_text().split()
    result={'uid':os.getuid(),'no_new_privileges':fields['NoNewPrivs'].strip()=='1',
            'ptrace_in_bounding_set':bool(int(fields['CapBnd'].strip(),16)&(1<<19)),
            'effective_capabilities':fields['CapEff'].strip(),
            'network_interfaces':sorted(p.name for p in Path('/sys/class/net').iterdir()),
            'memory_limit':(cgroup/'memory.max').read_text().strip(),
            'pids_limit':(cgroup/'pids.max').read_text().strip(),
            'cpu_quota':cpu,'docker_socket_mounted':Path('/var/run/docker.sock').exists()}
    result['passed']=(result['uid']!=0 and result['no_new_privileges'] and result['ptrace_in_bounding_set']
                      and result['network_interfaces']==['lo'] and result['memory_limit']=='1073741824'
                      and result['pids_limit']=='256' and cpu[0]!='max' and int(cpu[0])==2*int(cpu[1])
                      and not result['docker_socket_mounted'])
    return result

if __name__=='__main__':
    result=inspect_policy()
    print(json.dumps(result,sort_keys=True))
    raise SystemExit(not result['passed'])
