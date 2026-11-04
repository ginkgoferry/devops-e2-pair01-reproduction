"""Build/test the E6 image or collect one clean-build dependency report."""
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


def capture(*args):
    return subprocess.check_output(args, cwd=ROOT, text=True, encoding="utf-8").strip()


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def inspect(image):
    raw = json.loads(capture("docker", "image", "inspect", image))[0]
    return {"id": raw["Id"], "layers": raw["RootFS"]["Layers"], "os": raw["Os"],
            "arch": raw["Architecture"], "user": raw["Config"]["User"]}


def run(command, folder, timeout):
    folder.mkdir()
    write(folder / "command.json", command)
    with (folder / "stdout.log").open("wb") as out, (folder / "stderr.log").open("wb") as err:
        try:
            code = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=out,
                                  stderr=err, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = 124
            if "--cidfile" in command:
                cid = Path(command[command.index("--cidfile") + 1])
                if cid.is_file() and re.fullmatch("[0-9a-f]{64}", cid.read_text().strip()):
                    subprocess.run(["docker", "rm", "-f", cid.read_text().strip()],
                                   stdout=err, stderr=err, timeout=20, check=False)
    write(folder / "exit-code.json", {"exit_code": code})
    return code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["build", "e6"])
    parser.add_argument("--out", required=True)
    parser.add_argument("--image", default="e6-buildchecker:241250087")
    parser.add_argument("--base-image", default="e4-buildchecker:241250087")
    parser.add_argument("--fixed", action="store_true")
    parser.add_argument("--build-timeout", type=int, default=1200)
    args = parser.parse_args()
    if sys.platform != "linux" or args.build_timeout <= 0 or (args.fixed and args.stage != "e6"):
        parser.error("Use Linux, a positive build timeout, and --fixed only with e6.")
    if args.stage == "build" and args.image == args.base_image:
        parser.error("Use a distinct E6 image tag; do not replace the base image.")
    output = (ROOT / args.out).resolve()
    if (ROOT / "work").resolve() not in output.parents:
        parser.error("--out must be below work/")
    if capture("git", "status", "--porcelain"):
        parser.error("Commit source changes before collecting evidence.")
    output.mkdir(parents=True, exist_ok=False)
    write(output / "invocation.json", {
        "utc": datetime.now(timezone.utc).isoformat(), "stage": args.stage, "track": "A",
        "source_sha": capture("git", "rev-parse", "HEAD"), "worktree_status": "",
        "student": capture("git", "config", "--local", "user.name"),
        "origin": capture("git", "remote", "get-url", "origin"),
        "docker_server": capture("docker", "version", "--format", "{{.Server.Version}}"),
        "host_os": Path("/etc/os-release").read_text(), "architecture": os.uname().machine,
        "cpu_count": os.cpu_count(), "mem_total": Path("/proc/meminfo").read_text().splitlines()[0],
        "fixed": args.fixed, "image_tag": args.image,
    })
    limits = ["--network", "none", "--cpus", "2", "--memory", "1g", "--pids-limit", "256",
              "--security-opt", "no-new-privileges"]
    if args.stage == "build":
        base = inspect(args.base_image)
        write(output / "base-image.json", base)
        code = run(["docker", "build", "--progress=plain", "--network=none", "--build-arg",
                    f"BASE_IMAGE={args.base_image}", "-t", args.image, "services/buildchecker"],
                   output / "build", args.build_timeout)
        if code == 0:
            image = inspect(args.image)
            write(output / "image.json", image)
            if image["layers"][:len(base["layers"])] != base["layers"]:
                raise ValueError("Built image did not inherit the inspected E4 image.")
            code = run(["docker", "run", "--rm", *limits, "--cidfile",
                        str(output / "unit-tests/container-id.txt"), image["id"], "pytest", "-q"],
                       output / "unit-tests", 180)
    else:
        image = inspect(args.image)
        write(output / "image.json", image)
        fixture, evidence = output / "input", output / "evidence"
        shutil.copytree(FIXTURE, fixture)
        if args.fixed:
            path = fixture / "Makefile"
            raw = path.read_bytes()
            old = b"main.o: main.c unused.h"
            if raw.splitlines().count(old) != 1:
                raise ValueError("Review fixture before applying repair.")
            path.write_bytes(raw.replace(old, b"main.o: main.c config.h", 1))
        evidence.mkdir()
        uid, gid = os.getuid(), os.getgid()
        if uid == 0:
            uid = gid = 10001
            os.chown(evidence, uid, gid)
        code = run(["docker", "run", "--rm", *limits, "--cap-add", "SYS_PTRACE",
                    "--user", f"{uid}:{gid}", "-e", "HOME=/tmp", "--cidfile",
                    str(output / "runner/container-id.txt"),
                    "--mount", f"type=bind,src={fixture},dst=/fixture,readonly",
                    "--mount", f"type=bind,src={evidence},dst=/evidence",
                    image["id"], "python3", "-m", "buildchecker", "full-check",
                    "--fixture", "/fixture", "--out", "/evidence", "--fail-on-findings"],
                   output / "runner", 280)
    write(output / "sha256.json", {
        p.relative_to(output).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(output.rglob("*")) if p.is_file()
    })
    print(f"EVIDENCE_DIR={output}\nEXIT_CODE={code}")
    return code


if __name__ == "__main__":
    raise SystemExit(main())
