#!/usr/bin/env python3
"""Run the leader baseline, or replay a member's JSON command manifest."""

import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parents[1]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n")


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


class Recorder:
    def __init__(self, output):
        self.output = output
        self.commands = []
        self.checks = []
        self.path_labels = {str(ROOT): "e3/verification", str(REPO): "."}

    def normalize(self, text):
        for path, label in sorted(self.path_labels.items(), key=lambda x: -len(x[0])):
            text = text.replace(path, label)
        return text

    def run(self, name, argv, cwd, expected_exit=0, expected_stdout=None, timeout=120):
        started = time.monotonic()
        timed_out = False
        try:
            result = subprocess.run(argv, cwd=cwd, capture_output=True, text=True,
                                    errors="replace", timeout=timeout)
            code, stdout, stderr = result.returncode, result.stdout, result.stderr
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            code = None
            stdout = exc.stdout or b""
            stderr = exc.stderr or b""
            stdout = stdout.decode(errors="replace") if isinstance(stdout, bytes) else stdout
            stderr = stderr.decode(errors="replace") if isinstance(stderr, bytes) else stderr
        except OSError as exc:
            code, stdout, stderr = None, "", str(exc)
        passed = (not timed_out and code is not None and
                  (code != 0 if expected_exit == "nonzero" else code == expected_exit) and
                  (expected_stdout is None or stdout == expected_stdout))
        entry = {
            "name": name, "argv": [self.normalize(str(x)) for x in argv],
            "cwd": self.normalize(str(cwd)), "exit_code": code,
            "expected_exit": expected_exit, "expected_stdout": expected_stdout,
            "stdout": self.normalize(stdout), "stderr": self.normalize(stderr),
            "duration_seconds": round(time.monotonic() - started, 4),
            "timed_out": timed_out, "passed": passed,
        }
        self.commands.append(entry)
        write_json(self.output / "commands.json", self.commands)
        log_name = f"{len(self.commands):02d}-{name}.log"
        (self.output / log_name).write_text(
            f"argv: {entry['argv']}\ncwd: {entry['cwd']}\nexit_code: {code}\n"
            f"stdout:\n{entry['stdout']}\nstderr:\n{entry['stderr']}\n")
        self.check(name, passed)
        return entry

    def check(self, name, passed):
        self.checks.append({"name": name, "passed": bool(passed)})
        print(f"{'PASS' if passed else 'FAIL'} {name}")
        if not passed:
            raise RuntimeError(f"Check failed: {name}; see evidence logs")

    def snapshot(self, name, work):
        target = self.output / "snapshots" / name
        target.mkdir(parents=True)
        for filename in ("main.c", "config.h", "Makefile", "main.d"):
            path = work / filename
            if path.exists():
                shutil.copy2(path, target / filename)


def version(argv):
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=20)
        return {"exit_code": result.returncode,
                "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"exit_code": None, "error": str(exc)}


def environment(output):
    git = subprocess.run(["git", "rev-parse", "HEAD"], cwd=REPO,
                         capture_output=True, text=True)
    status = subprocess.run(["git", "status", "--short"], cwd=REPO,
                            capture_output=True, text=True)
    branch = subprocess.run(["git", "branch", "--show-current"], cwd=REPO,
                            capture_output=True, text=True)
    env = {"recorded_at": datetime.now(timezone.utc).isoformat(),
           "system": platform.system(), "release": platform.release(),
           "architecture": platform.machine(), "python": sys.version,
           "base_commit": git.stdout.strip(), "branch": branch.stdout.strip(),
           "working_tree_status": status.stdout,
           "tools": {name: version([name, "--version"]) for name in ("git", "make", "cc", "docker")},
           "docker_engine": version(["docker", "info", "--format", "{{.OSType}} {{.Architecture}}"])}
    write_json(output / "environment.json", env)


def change_header(work, value, recorder):
    # GNU Make 3.81 compares second-resolution timestamps. Wait before editing.
    time.sleep(1.1)
    header = work / "config.h"
    header.write_text(f"#define VALUE {value}\n")
    os.utime(header, None)
    recorder.check(f"header-value-{value}-newer-than-object",
                   header.stat().st_mtime > (work / "main.o").stat().st_mtime)


def leader_baseline(recorder):
    with tempfile.TemporaryDirectory(prefix="e3-leader-") as temp:
        work = Path(temp)
        recorder.path_labels[str(work)] = "<isolated-workspace>"
        for filename in ("main.c", "config.h", "Makefile"):
            shutil.copy2(ROOT / "fixtures" / "implicit" / filename, work / filename)
        recorder.snapshot("01-original", work)
        recorder.run("original-build", ["make"], work)
        recorder.run("original-output", ["./app"], work, expected_stdout="1\n")
        change_header(work, 2, recorder)
        recorder.run("unrepaired-incremental", ["make"], work)
        recorder.run("stale-output", ["./app"], work, expected_stdout="1\n")
        recorder.snapshot("02-stale", work)
        recorder.run("unrepaired-clean", ["make", "clean"], work)
        recorder.run("unrepaired-rebuild", ["make"], work)
        recorder.run("clean-output", ["./app"], work, expected_stdout="2\n")

        (work / "config.h").write_text("#define VALUE 1\n")
        patch = ROOT / "patches" / "implicit.patch"
        recorder.run("implicit-apply-check", ["git", "apply", "--check", str(patch)], work)
        recorder.run("implicit-apply", ["git", "apply", str(patch)], work)
        recorder.run("implicit-clean", ["make", "clean"], work)
        recorder.run("implicit-build", ["make"], work)
        recorder.run("implicit-output-1", ["./app"], work, expected_stdout="1\n")
        dependency_text = (work / "main.d").read_text()
        recorder.check("generated-dependency-includes-config",
                       "main.o:" in dependency_text and "config.h" in dependency_text)
        recorder.snapshot("03-implicit-built", work)
        for value in (2, 3):
            change_header(work, value, recorder)
            entry = recorder.run(f"implicit-incremental-{value}", ["make"], work)
            recorder.check(f"compiler-ran-for-value-{value}", "-MMD -MP -c" in entry["stdout"])
            recorder.run(f"implicit-output-{value}", ["./app"], work,
                         expected_stdout=f"{value}\n")
        recorder.snapshot("04-implicit-verified", work)

        known_good = (work / "Makefile").read_bytes()
        good_hash = sha256(work / "Makefile")
        bad_patch = ROOT / "patches" / "invalid.patch"
        decision = {"candidate": "patches/invalid.patch", "decision": "PENDING",
                    "known_good_makefile_sha256": good_hash}
        try:
            recorder.run("invalid-apply-check", ["git", "apply", "--check", str(bad_patch)], work)
            recorder.run("invalid-apply", ["git", "apply", str(bad_patch)], work)
            recorder.snapshot("05-invalid-candidate", work)
            recorder.run("invalid-clean", ["make", "clean"], work)
            failure = recorder.run("invalid-build", ["make"], work, expected_exit="nonzero")
            decision.update(decision="REJECT", reason="Candidate build exits nonzero",
                            observed_exit_code=failure["exit_code"])
        finally:
            (work / "Makefile").write_bytes(known_good)
            decision["restored_makefile_sha256"] = sha256(work / "Makefile")
            write_json(recorder.output / "candidate-decision.json", decision)
        recorder.check("known-good-makefile-restored", sha256(work / "Makefile") == good_hash)
        recorder.run("restored-clean", ["make", "clean"], work)
        recorder.run("restored-build", ["make"], work)
        recorder.run("restored-output", ["./app"], work, expected_stdout="3\n")
        recorder.snapshot("06-restored", work)


def replay_manifest(path, recorder):
    manifest = json.loads(path.read_text())
    for key in ("sample_id", "source_version", "provenance", "steps"):
        if not manifest.get(key):
            raise ValueError(f"Manifest requires {key}")
    write_json(recorder.output / "input-manifest.json", manifest)
    for index, step in enumerate(manifest["steps"], 1):
        argv = step["argv"]
        if not isinstance(argv, list) or not argv or not all(isinstance(x, str) for x in argv):
            raise ValueError("argv must be a nonempty string array")
        cwd = (path.parent / step.get("cwd", ".")).resolve()
        expected_exit = step["expected_exit"]
        if expected_exit != "nonzero" and (type(expected_exit) is not int):
            raise ValueError("expected_exit must be an integer or nonzero")
        recorder.run(f"manifest-step-{index}", argv, cwd, expected_exit,
                     step.get("expected_stdout"), step.get("timeout_seconds", 120))
        for filename in step.get("expected_files", []):
            recorder.check(f"step-{index}-file-{filename}", (cwd / filename).is_file())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--manifest", type=Path, help="Replay a member's JSON command manifest")
    modes.add_argument("--clib-source", type=Path, help="Verify real clib using a local upstream clone")
    parser.add_argument("--repair-ref", help="Full research-repo commit containing member2 e3/repair inputs")
    parser.add_argument("--output", type=Path, help="New evidence directory; existing paths rejected")
    args = parser.parse_args()
    if args.repair_ref and not args.clib_source:
        parser.error("--repair-ref requires --clib-source")
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = args.output or ROOT / "evidence" / timestamp
    output.mkdir(parents=True, exist_ok=False)
    recorder = Recorder(output)
    inputs = [ROOT / "verify.py", *sorted((ROOT / "fixtures" / "implicit").iterdir()),
              *sorted((ROOT / "patches").iterdir())]
    if args.manifest:
        inputs.append(args.manifest.resolve())
    if args.clib_source:
        inputs += [ROOT / "clib_baseline.py", ROOT / "fixtures" / "clib" / "oracle.json"]
    write_json(output / "input-hashes.json", {
        recorder.normalize(str(p)): sha256(p) for p in inputs if p.is_file()})
    environment(output)
    failure = None
    try:
        if args.clib_source:
            from clib_baseline import clib_baseline
            clib_baseline(recorder, args.clib_source.resolve(), args.repair_ref)
        elif args.manifest:
            replay_manifest(args.manifest.resolve(), recorder)
        else:
            leader_baseline(recorder)
    except Exception as exc:
        failure = str(exc)
    write_json(output / "summary.json", {
        "mode": "clib-leader-baseline" if args.clib_source else
                "member-manifest" if args.manifest else "leader-baseline",
        "status": "FAILED" if failure else "PASSED", "error": failure,
        "checks": recorder.checks,
        "scope": "Reference baseline behavior; no DRAFT/MDFixer automatic execution or A-group recheck asserted"})
    print(f"EVIDENCE_DIR={output}")
    if failure:
        print(failure, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
