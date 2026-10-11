import hashlib,json
from pathlib import Path
root=Path(__file__).resolve().parent
for run in (root/'evidence').iterdir():
    if run.is_dir():
        manifest=json.loads((run/'sha256.json').read_text())
        for name,digest in manifest.items():
            assert hashlib.sha256((run/name).read_bytes()).hexdigest()==digest, str(run/name)
print('All evidence SHA256 manifests verified')
