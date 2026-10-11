#!/usr/bin/env python3
"""Download and unpack tracing tools in a fresh temporary directory, without sudo."""
import glob
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parent
base = Path(tempfile.mkdtemp(prefix='e3-a-strace-'))
for package in ('strace', 'libunwind8'):
    p = subprocess.run(['apt-get','download',package],cwd=base,text=True,capture_output=True)
    (base / (package+'-download.log')).write_text(p.stdout+p.stderr)
    p.check_returncode()
for archive in glob.glob(str(base/'*.deb')):
    subprocess.run(['dpkg-deb','-x',archive,str(base/'extracted')],check=True)
os.environ['LD_LIBRARY_PATH'] = str(base/'extracted/usr/lib/x86_64-linux-gnu') + (':' + os.environ['LD_LIBRARY_PATH'] if os.environ.get('LD_LIBRARY_PATH') else '')
print('TRACE_TOOLS_DIR='+str(base), flush=True)
subprocess.run(['python3',str(root/'run.py'),'--strace',str(base/'extracted/usr/bin/strace')],check=True)
