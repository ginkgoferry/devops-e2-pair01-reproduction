import io
import json
from pathlib import Path
import tempfile
import subprocess
import unittest
from unittest.mock import patch

from buildchecker import cli
from buildchecker.smoke import evaluate, run_smoke


class SmokeTests(unittest.TestCase):
    def test_evaluate_accepts_expected_build_and_trace(self):
        result = evaluate(0, 0, "1\n", '123 openat(AT_FDCWD, "config.h", O_RDONLY) = 3\n')
        self.assertTrue(result["passed"])
        self.assertTrue(result["config_h_opened"])
        self.assertEqual(result["make_exit_code"], 0)
        self.assertEqual(result["app_exit_code"], 0)

    def test_evaluate_rejects_missing_header_access(self):
        self.assertFalse(evaluate(0, 0, "1\n", "")["passed"])

    def test_evaluate_rejects_wrong_program_output(self):
        trace = 'openat(AT_FDCWD, "config.h", O_RDONLY) = 3'
        self.assertFalse(evaluate(0, 0, "2\n", trace)["passed"])

    def test_failed_header_open_is_not_access_evidence(self):
        trace = 'openat(AT_FDCWD, "config.h", O_RDONLY) = -1 ENOENT (No such file)'
        self.assertFalse(evaluate(0, 0, "1\n", trace)["passed"])

    def test_failed_build_or_application_is_rejected(self):
        trace = 'openat(AT_FDCWD, "config.h", O_RDONLY) = 3'
        self.assertFalse(evaluate(1, 0, "1\n", trace)["passed"])
        self.assertFalse(evaluate(0, 1, "1\n", trace)["passed"])

    def prepare_fixture(self, root):
        fixture = root / "source"
        fixture.mkdir()
        for name in ("Makefile", "main.c", "config.h", "unused.h"):
            (fixture / name).write_text("source", encoding="utf-8")
        (fixture / "app").write_text("stale binary", encoding="utf-8")
        (fixture / "main.o").write_text("stale object", encoding="utf-8")
        return fixture

    def test_real_runner_interface_saves_logs_and_ignores_stale_artifacts(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = self.prepare_fixture(root)
            trace = root / "evidence/trace.log"
            def execute(args, **kwargs):
                if args[0] == "strace":
                    self.assertFalse((kwargs["cwd"] / "app").exists())
                    self.assertFalse((kwargs["cwd"] / "main.o").exists())
                    Path(args[args.index("-o") + 1]).write_text(
                        'openat(AT_FDCWD, "config.h", O_RDONLY) = 3\n', encoding="utf-8")
                    return subprocess.CompletedProcess(args, 0, "gcc main.c\n", "")
                return subprocess.CompletedProcess(args, 0, "1\n", "")
            with patch("buildchecker.smoke.subprocess.run", side_effect=execute):
                result = run_smoke(fixture, trace)
            self.assertTrue(result["passed"])
            self.assertEqual((trace.parent / "make.stdout.log").read_text(), "gcc main.c\n")
            self.assertEqual((trace.parent / "app.stdout.log").read_text(), "1\n")
            self.assertEqual((fixture / "app").read_text(), "stale binary")

    def test_existing_trace_cannot_be_reused(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            fixture = self.prepare_fixture(root)
            trace = root / "trace.log"
            trace.write_text('openat(AT_FDCWD, "config.h", O_RDONLY) = 3')
            with patch("buildchecker.smoke.subprocess.run") as execute:
                self.assertFalse(run_smoke(fixture, trace)["passed"])
                execute.assert_not_called()

    def test_timeout_returns_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.prepare_fixture(Path(directory))
            with patch("buildchecker.smoke.subprocess.run", side_effect=subprocess.TimeoutExpired("strace", 1)):
                self.assertEqual(run_smoke(fixture)["error"], "smoke timeout")

    def test_missing_strace_returns_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.prepare_fixture(Path(directory))
            with patch("buildchecker.smoke.subprocess.run", side_effect=FileNotFoundError):
                self.assertFalse(run_smoke(fixture)["passed"])

    def test_make_failure_does_not_run_application(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.prepare_fixture(Path(directory))
            with patch("buildchecker.smoke.subprocess.run", return_value=
                       subprocess.CompletedProcess([], 2, "", "compile error")) as execute:
                result = run_smoke(fixture)
            self.assertFalse(result["passed"])
            self.assertEqual(result["make_exit"], 2)
            self.assertEqual(execute.call_count, 1)

    def test_nonpositive_timeout_is_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            fixture = self.prepare_fixture(Path(directory))
            self.assertFalse(run_smoke(fixture, timeout=0)["passed"])

    def test_missing_fixture_is_structured_failure(self):
        with tempfile.TemporaryDirectory() as directory:
            result = run_smoke(Path(directory))
        self.assertFalse(result["passed"])
        self.assertIn("Makefile", result["missing"])

    def test_cli_smoke_exit_follows_result(self):
        output = io.StringIO()
        with patch.object(cli, "run_smoke", return_value={"passed": False, "error": "fixture"}), \
                patch("sys.stdout", output):
            self.assertEqual(cli.main(["smoke"]), 1)
        self.assertEqual(json.loads(output.getvalue())["error"], "fixture")


if __name__ == "__main__":
    unittest.main()
