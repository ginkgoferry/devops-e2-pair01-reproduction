"""Run only student 241250087's A-track build, tests, E8, and E9."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess

ROOT = Path(__file__).resolve().parent


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


def inspect(image):
    d = json.loads(subprocess.check_output(["docker", "image", "inspect", image]))[0]
    return {k: d[k] for k in ("Id", "Architecture", "Os", "RootFS")}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("stage", choices=["build", "tests", "e8", "e9"])
    p.add_argument("--out", required=True)
    p.add_argument("--image", default="course-e8e10:241250087")
    p.add_argument("--base-image", default="e7-buildchecker:241250087")
    args = p.parse_args()
    if os.name != "posix" or git("status", "--porcelain"):
        p.error("Run on Linux with a clean committed working tree.")
    out = (ROOT / args.out).resolve()
    if (ROOT / "work").resolve() not in out.parents:
        p.error("Use a fresh directory below work/.")
    out.mkdir(parents=True, exist_ok=False)
    uid, gid = os.getuid(), os.getgid()
    if uid == 0:
        uid = gid = 10001
        os.chown(out, uid, gid)
    meta = {"stage": args.stage, "track": "A", "student": git("config", "--local", "user.name"),
            "source_sha": git("rev-parse", "HEAD"), "worktree_status": "",
            "origin": git("remote", "get-url", "origin"), "utc": datetime.now(timezone.utc).isoformat(),
            "host_os": Path("/etc/os-release").read_text(), "machine": os.uname().machine,
            "kernel": os.uname().release, "cpu_count": os.cpu_count(),
            "mem_total": Path("/proc/meminfo").read_text().splitlines()[0]}
    write(out / "invocation.json", meta)
    if args.stage == "build":
        if args.image == args.base_image:
            p.error("Do not replace the E7 base image.")
        base = inspect(args.base_image)
        write(out / "base-image.json", base)
        command = ["docker", "build", "--network", "none", "--progress=plain",
                   "--build-arg", "BASE_IMAGE=" + args.base_image, "-f",
                   "labs/e8e10/environment/Dockerfile.241250087", "-t", args.image,
                   "labs/e8e10/environment"]
    else:
        image = inspect(args.image)
        write(out / "image.json", image)
        command = ["docker", "run", "--rm", "--network", "none", "--cap-add", "SYS_PTRACE",
                   "--cpus", "2", "--memory", "1g", "--pids-limit", "256",
                   "--security-opt", "no-new-privileges", "--user", f"{uid}:{gid}",
                   "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
                   "-e", "PYTHONPATH=/course/labs/e8e10:/app",
                   "--cidfile", str(out / "container-id.txt"),
                   "--mount", f"type=bind,src={ROOT},dst=/course,readonly",
                   "--mount", f"type=bind,src={ROOT / 'work'},dst=/course/work",
                   "-w", "/course", image["Id"], "python3"]
        if args.stage == "tests":
            command += ["-m", "unittest", "discover", "-s", "labs/e8e10", "-p", "test_*.py", "-v"]
        else:
            command += ["labs/e8e10/run_student_241250087.py", args.stage,
                        "--out", "/course/" + out.relative_to(ROOT).as_posix()]
    write(out / "command.json", command)
    with (out / "stdout.log").open("wb") as stdout, (out / "stderr.log").open("wb") as stderr:
        try:
            code = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL,
                                  stdout=stdout, stderr=stderr, timeout=900).returncode
        except subprocess.TimeoutExpired:
            code = 124
            cid = out / "container-id.txt"
            if cid.is_file() and re.fullmatch("[0-9a-f]{64}", cid.read_text().strip()):
                subprocess.run(["docker", "rm", "-f", cid.read_text().strip()],
                               stdout=stderr, stderr=stderr, timeout=20, check=False)
    write(out / "exit-code.json", {"exit_code": code})
    if args.stage == "build" and code == 0:
        image = inspect(args.image)
        assert inspect(args.base_image)["Id"] == base["Id"]
        assert image["RootFS"]["Layers"][:len(base["RootFS"]["Layers"])] == base["RootFS"]["Layers"]
        write(out / "image.json", image)
    write(out / "sha256.json", {
        x.relative_to(out).as_posix(): hashlib.sha256(x.read_bytes()).hexdigest()
        for x in sorted(out.rglob("*")) if x.is_file() and ".git" not in x.relative_to(out).parts})
    print(f"STAGE={args.stage} EXIT={code} OUT={out}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
