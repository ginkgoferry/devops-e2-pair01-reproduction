"""组长执行链路回归；使用临时仓库和替身Docker，不依赖网络。"""
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

BASE = Path(__file__).resolve().parents[2]


def execute(args, cwd, env=None):
    return subprocess.run(args, cwd=cwd, env=env, capture_output=True, text=True)


def initialize(root):
    for args in (["init", "-q"], ["config", "user.name", "241051006"],
                 ["config", "user.email", "241051006@localhost"]):
        subprocess.run(["git", *args], cwd=root, check=True)


class SecretScanTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        initialize(self.root)
        self.env = self.root / "nested/.env"
        self.env.parent.mkdir()
        self.env.write_text("")
        self.env.chmod(0o600)
        (self.root / ".gitignore").write_text(".env\n")
        subprocess.run(["git", "add", ".gitignore"], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "initial"], cwd=self.root, check=True)

    def scan(self, *args, env=None):
        return execute([sys.executable, str(BASE / "scripts/secret_scan.py"),
                        str(self.env.parent), "--env-file", str(self.env), *args],
                       self.root, env)

    def test_staged_key_outside_service_is_masked_and_cleanup_passes(self):
        value = "sk-" + "reviewfixture123456789012345"
        path = self.root / "outside.txt"
        path.write_text(value)
        subprocess.run(["git", "add", path.name], cwd=self.root, check=True)
        result = self.scan("--history")
        self.assertEqual(result.returncode, 1)
        self.assertIn(path.name, result.stdout)
        self.assertNotIn(value, result.stdout + result.stderr)
        subprocess.run(["git", "rm", "--cached", "-q", path.name], cwd=self.root, check=True)
        path.unlink()
        self.assertEqual(self.scan("--history").returncode, 0)

    def test_deleted_key_is_still_found_in_history(self):
        path = self.root / "old.txt"
        path.write_text("sk-" + "historyfixture123456789012")
        subprocess.run(["git", "add", path.name], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "fixture"], cwd=self.root, check=True)
        subprocess.run(["git", "rm", "-q", path.name], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "remove fixture"], cwd=self.root, check=True)
        self.assertEqual(self.scan().returncode, 0)
        result = self.scan("--history")
        self.assertEqual(result.returncode, 1)
        self.assertIn("git-history", result.stdout)

    def test_env_permissions_are_checked_in_service_directory(self):
        self.env.chmod(0o644)
        self.assertEqual(self.scan().returncode, 1)
        self.env.chmod(0o600)
        self.assertEqual(self.scan().returncode, 0)

    def test_missing_git_history_is_not_reported_clean(self):
        with tempfile.TemporaryDirectory() as directory:
            result = execute([sys.executable, str(BASE / "scripts/secret_scan.py"),
                              directory, "--history"], self.root)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("未发现问题", result.stdout)

    def test_failed_git_history_is_not_reported_clean(self):
        fake = self.root / "bin"
        fake.mkdir()
        real_git = shutil.which("git")
        wrapper = fake / "git"
        wrapper.write_text(f'#!/bin/sh\nfor arg in "$@"; do [ "$arg" != log ] || exit 7; done\nexec "{real_git}" "$@"\n')
        wrapper.chmod(0o755)
        env = dict(os.environ, PATH=str(fake) + os.pathsep + os.environ["PATH"])
        result = self.scan("--history", env=env)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("未发现问题", result.stdout)

    def test_image_inspection_failure_is_not_reported_clean(self):
        fake = self.root / "bin"
        fake.mkdir()
        wrapper = fake / "docker"
        wrapper.write_text("#!/bin/sh\nprintf 'sensitive stderr' >&2\nexit 8\n")
        wrapper.chmod(0o755)
        env = dict(os.environ, PATH=str(fake) + os.pathsep + os.environ["PATH"])
        result = self.scan("--image", "missing-image", env=env)
        self.assertEqual(result.returncode, 2)
        self.assertNotIn("未发现问题", result.stdout)
        self.assertNotIn("sensitive stderr", result.stderr)


class MakefileTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        initialize(self.root)
        shutil.copy(BASE / "Makefile", self.root)
        scripts = self.root / "scripts"
        scripts.mkdir()
        shutil.copy(BASE / "scripts/record_run.py", scripts)
        (self.root / ".gitignore").write_text("work/\n.env\nbin/\nevents\n")
        (self.root / ".env.example").write_text("LLM_API_KEY=\n")
        (self.root / "services/draft").mkdir(parents=True)
        (self.root / "services/draft/Dockerfile").write_text("ARG BASE_IMAGE=fixture\nFROM fixture\n")
        for name, event in [("doctor.py", "doctor"), ("secret_scan.py", "scan")]:
            (scripts / name).write_text(
                'import os,sys\nfrom pathlib import Path\n'
                f'event={event!r}\n'
                'with open(os.environ["EVENTS"],"a") as f:f.write(event+"\\n")\n'
                'if "--out" in sys.argv:Path(sys.argv[sys.argv.index("--out")+1]).write_text("{}")\n'
                'print(event)\nraise SystemExit(7 if os.environ.get("FAIL_STAGE")==event else 0)\n')
        binary = self.root / "bin"
        binary.mkdir()
        docker = binary / "docker"
        docker.write_text('''#!/usr/bin/env python3
import json,os,sys
args=sys.argv[1:]
if args[:2]==['image','inspect']: stage='inspect'; output='{}'
elif 'build' in args: stage='build'; output='built'
elif 'cat' in args: stage='toolchain'; output='git=fixture'
elif 'pytest' in args: stage='test'; output='tests passed'
else: stage='smoke'; output=json.dumps({'passed':True})
with open(os.environ['EVENTS'],'a') as f:f.write(stage+'\\n')
print(output)
raise SystemExit(9 if os.environ.get('FAIL_STAGE')==stage else 0)
''')
        docker.chmod(0o755)
        timer = binary / "timeout"
        timer.write_text('#!/bin/sh\nshift\nexec "$@"\n')
        timer.chmod(0o755)
        self.env = dict(os.environ, PATH=str(binary) + os.pathsep + os.environ["PATH"],
                        EVENTS=str(self.root / "events"))
        subprocess.run(["git", "add", "."], cwd=self.root, check=True)
        subprocess.run(["git", "commit", "-qm", "initial"], cwd=self.root, check=True)

    def run_make(self, *args):
        return execute(["make", "--no-print-directory", *args], self.root, self.env)

    def events(self):
        path = self.root / "events"
        return path.read_text().splitlines() if path.exists() else []

    def test_parallel_all_is_serial_and_uses_one_evidence_directory(self):
        result = self.run_make("-j8", "all")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(self.events(), ["doctor", "build", "inspect", "toolchain", "test", "smoke", "scan"])
        runs = list((self.root / "work").iterdir())
        self.assertEqual(len(runs), 1)
        for name in ["source.json", "env.json", "build.log", "image.json", "toolchain.lock", "test.log", "smoke.json", "secret-scan.txt"]:
            self.assertTrue((runs[0] / name).is_file(), name)
        self.assertEqual((self.root / ".env").stat().st_mode & 0o777, 0o600)

    def test_failure_stops_before_later_steps(self):
        for stage in ["doctor", "build", "inspect", "toolchain", "test", "smoke", "scan"]:
            with self.subTest(stage=stage):
                (self.root / "events").unlink(missing_ok=True)
                self.env["FAIL_STAGE"] = stage
                result = self.run_make("all")
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(self.events()[-1], stage)

    def test_tee_failure_is_not_hidden(self):
        tee = self.root / "bin/tee"
        tee.write_text("#!/bin/sh\nexit 5\n")
        tee.chmod(0o755)
        result = self.run_make("build")
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("inspect", self.events())

    def test_separate_invocations_do_not_overwrite_runs(self):
        self.assertEqual(self.run_make("doctor").returncode, 0)
        self.assertEqual(self.run_make("doctor").returncode, 0)
        self.assertEqual(len(list((self.root / "work").iterdir())), 2)

    def test_precreated_run_directory_still_gets_source_record(self):
        folder = self.root / "work/manual"
        folder.mkdir(parents=True)
        result = self.run_make("RUN=work/manual", "doctor")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((folder / "source.json").is_file())

    def test_memory_override_is_explicit_and_default_stays_unchanged(self):
        result = self.run_make("MIN_MEM_GIB=1.5", "doctor")
        self.assertEqual(result.returncode, 0)
        self.assertIn('--min-mem-gib "1.5"', result.stdout)
        default = self.run_make("doctor")
        self.assertEqual(default.returncode, 0)
        self.assertIn('--min-mem-gib "3.5"', default.stdout)

    def test_dirty_source_has_commit_and_content_hash(self):
        path = self.root / ".env.example"
        path.write_text("\n".join(["LLM_API_KEY=", "LLM_MODEL=", ""]))
        self.assertEqual(self.run_make("doctor").returncode, 0)
        record = json.loads(next((self.root / "work").glob("*/source.json")).read_text())
        self.assertEqual(len(record["commit"]), 40)
        self.assertIn(".env.example", record["changed_inputs"])
        self.assertIn(".env.example", record["worktree_status"])


class DoctorTests(unittest.TestCase):
    def check_memory(self, extra_args, expected_code):
        spec = importlib.util.spec_from_file_location("e4_doctor", BASE / "scripts/doctor.py")
        doctor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(doctor)

        def fake_sh(args):
            if args[:3] == ["git", "config", "--local"]:
                return 0, "241051006" if args[-1] == "user.name" else "241051006@localhost"
            if args[:3] == ["git", "config", "--global"]:
                return 1, ""
            if args[:2] == ["docker", "info"]:
                return 0, "[]"
            return 0, "fixture-version"

        with tempfile.TemporaryDirectory() as directory:
            out = Path(directory) / "env.json"
            sock = Path(directory) / "sock"
            sock.touch()
            with patch.object(sys, "argv", ["doctor.py", "--out", str(out), *extra_args]), \
                 patch.object(doctor, "sh", fake_sh), patch.object(doctor, "SOCK", str(sock)), \
                 patch.object(doctor, "mem_gib", return_value=1.7), \
                 patch.object(doctor.platform, "system", return_value="Linux"), \
                 patch.object(doctor.os, "cpu_count", return_value=2), \
                 patch.object(doctor.shutil, "disk_usage", return_value=SimpleNamespace(free=80 * 2**30)):
                with self.assertRaises(SystemExit) as raised:
                    doctor.main()
            self.assertEqual(raised.exception.code, expected_code)
            record = json.loads(out.read_text())
            return record

    def test_real_memory_threshold_remains_a_failure(self):
        record = self.check_memory([], 1)
        self.assertEqual(record["problems"], ["mem_gib=1.7 低于最低要求 3.5"])
        self.assertFalse(record["resource_policy"]["adapted"])

    def test_explicit_low_memory_policy_is_recorded(self):
        record = self.check_memory(["--min-mem-gib", "1.5"], 0)
        self.assertEqual(record["problems"], [])
        self.assertEqual(record["resource_policy"], {
            "default_min_mem_gib": 3.5, "effective_min_mem_gib": 1.5, "adapted": True})
        self.assertTrue(any("资源适配配置" in warning for warning in record["warnings"]))

    def test_invalid_memory_policy_is_rejected(self):
        spec = importlib.util.spec_from_file_location("e4_doctor_invalid", BASE / "scripts/doctor.py")
        doctor = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(doctor)
        for value in ["0", "-1", "nan", "inf", "wrong"]:
            with self.subTest(value=value), patch.object(sys, "argv", ["doctor.py", "--min-mem-gib", value]):
                with self.assertRaises(SystemExit) as raised:
                    doctor.main()
                self.assertEqual(raised.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
