"""A-track E5 evidence collection, adapted from the course lab_cloud.py."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "../../e4/A-buildchecker/fixtures/md-rd"
BUILD = """set -eu
cd /evidence
id
make --version | head -n 1
cc --version | head -n 1
strace --version | head -n 1
python3 --version
cat /opt/toolchain.lock
cp -R /input/. .
mkdir trace
make clean >clean.log 2>clean-stderr.log
strace -ff -s 4096 -o trace/t -e trace=%file,%process make -p app >make-db.txt 2>build-stderr.log
./app >program-output.txt 2>program-stderr.log
cat program-output.txt
"""


def capture(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, encoding="utf-8").strip()


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["e5"])
    parser.add_argument("--out", required=True, help="new directory below work/")
    parser.add_argument("--image", default="e4-buildchecker:241250087")
    args = parser.parse_args()
    if sys.platform != "linux":
        parser.error("Run on the team's Linux Docker host.")
    output = (ROOT / args.out).resolve()
    if (ROOT / "work").resolve() not in output.parents:
        parser.error("--out must be below work/")
    sha = capture("git", "rev-parse", "HEAD")
    status = capture("git", "status", "--porcelain")
    if status:
        parser.error("Commit source changes before collecting evidence.")
    image = json.loads(capture("docker", "image", "inspect", "--format",
                               "{{json .Id}}", args.image))
    output.mkdir(parents=True, exist_ok=False)
    fixture, evidence, runner = (output / name for name in ("input", "evidence", "runner"))
    shutil.copytree(FIXTURE, fixture)
    evidence.mkdir()
    runner.mkdir()
    uid, gid = os.getuid(), os.getgid()
    if uid == 0:
        uid = gid = 10001
        os.chown(evidence, uid, gid)
    cid = runner / "container-id.txt"
    command = ["docker", "run", "--rm", "--network", "none", "--cap-add", "SYS_PTRACE",
               "--cpus", "2", "--memory", "1g", "--pids-limit", "256",
               "--security-opt", "no-new-privileges", "--user", f"{uid}:{gid}",
               "-e", "HOME=/tmp", "--cidfile", str(cid),
               "--mount", f"type=bind,src={fixture},dst=/input,readonly",
               "--mount", f"type=bind,src={evidence},dst=/evidence",
               image, "bash", "-c", BUILD]
    write(output / "invocation.json", {
        "stage": "E5", "track": "A", "utc": datetime.now(timezone.utc).isoformat(),
        "source_sha": sha, "worktree_status": status, "origin": capture("git", "remote", "get-url", "origin"),
        "student": capture("git", "config", "--local", "user.name"),
        "host_os": Path("/etc/os-release").read_text(), "architecture": os.uname().machine,
        "kernel": os.uname().release, "cpu_count": os.cpu_count(),
        "mem_total": Path("/proc/meminfo").read_text().splitlines()[0],
        "disk_free_bytes": shutil.disk_usage(output).free,
        "docker_server": capture("docker", "version", "--format", "{{.Server.Version}}"),
        "image_tag": args.image, "image_id": image,
        "image_platform": capture("docker", "image", "inspect", "--format", "{{.Os}}/{{.Architecture}}", image),
    })
    write(runner / "command.json", command)
    with (runner / "stdout.log").open("wb") as stdout, (runner / "stderr.log").open("wb") as stderr:
        try:
            code = subprocess.run(command, stdin=subprocess.DEVNULL, stdout=stdout, stderr=stderr,
                                  timeout=180).returncode
        except subprocess.TimeoutExpired:
            code = 124
            if cid.is_file() and re.fullmatch("[0-9a-f]{64}", cid.read_text().strip()):
                subprocess.run(["docker", "rm", "-f", cid.read_text().strip()],
                               stdout=stderr, stderr=stderr, timeout=20, check=False)
    write(runner / "exit-code.json", {"exit_code": code})
    write(output / "sha256.json", {
        p.relative_to(output).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(output.rglob("*")) if p.is_file()
    })
    print(f"EVIDENCE_DIR={output}\nE5_EXIT_CODE={code}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
