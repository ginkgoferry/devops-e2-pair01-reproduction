"""Build-flow orchestration tests for ``auto_build``.

These cover the failure-stop, timeout and error-classification paths that the
E5 baseline (``test_workflow_failures.py``) does not exercise: pre-flight input
validation, the second-round candidate build timeout, ``docker image inspect``
failure/timeout, saved artifacts, and additional ``classify_failure`` variants.

All Docker invocations are stubbed with a deterministic fake so the tests run
without a daemon; ``auto_build`` itself is exercised end-to-end.
"""
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from draft import autobuild as workflow

BASE = 'FROM python:3.13-slim\nWORKDIR /work\nCOPY main.c Makefile ./\nRUN make\nCMD ["./hello"]\n'
PIN = "FROM python:3.13-slim@sha256:" + "a" * 64
CANDIDATE = BASE.replace("FROM python:3.13-slim", PIN).replace(
    "RUN make", "RUN apt-get update && apt-get install -y build-essential\nRUN make")
IMAGE = "sha256:" + "b" * 64
MISSING_MAKE_LOG = "/bin/sh: 1: make: not found"


class BuildFlowTestCase(unittest.TestCase):
    """Shared fixture + a stub ``execute`` driven by a single mode switch."""

    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.fixture = self.root / "fixture"
        self.fixture.mkdir()
        (self.fixture / "Dockerfile.broken").write_text(BASE)
        (self.fixture / "Makefile").write_text("all:\n\tcc main.c -o hello\n")
        (self.fixture / "main.c").write_text("int main(void){return 0;}\n")
        self.candidate = self.root / "candidate"
        self.candidate.write_text(CANDIDATE)
        self.calls = []

    def tearDown(self):
        self._tmp.cleanup()

    def make_execute(self, mode="ok"):
        def fake_execute(argv, stdout, stderr, timeout):
            self.calls.append(argv)
            stdout, stderr = Path(stdout), Path(stderr)
            stdout.write_text("")
            stderr.write_text("")
            if argv[1] == "build":
                if stdout.parent.name == "iter-01":
                    stderr.write_text(MISSING_MAKE_LOG)
                    return 1
                if mode == "round2-timeout":
                    raise TimeoutError("stub round-2 build timeout")
                return 0
            if argv[1:3] == ["image", "inspect"]:
                if mode == "inspect-fail":
                    stderr.write_text("no such image")
                    return 1
                if mode == "inspect-timeout":
                    raise TimeoutError("stub inspect timeout")
                stdout.write_text(json.dumps([{"Id": IMAGE}]))
                return 0
            if argv[1] == "run":
                Path(argv[argv.index("--cidfile") + 1]).write_text("c" * 64)
                stdout.write_text("hello E3\n")
                return 0
            if argv[1] == "rm":
                return 0
            raise AssertionError(f"Unexpected command: {argv}")
        return fake_execute

    def run_flow(self, mode="ok", **overrides):
        kwargs = dict(fixture=self.fixture, candidate=self.candidate,
                      output=self.root / "output", expected_output="hello E3")
        kwargs.update(overrides)
        with patch.object(workflow, "os", SimpleNamespace(name="posix")), \
             patch.object(workflow, "execute", self.make_execute(mode)):
            return workflow.auto_build(**kwargs)


class PreflightValidationTests(BuildFlowTestCase):
    def test_non_posix_rejected(self):
        with patch.object(workflow, "os", SimpleNamespace(name="nt")):
            with self.assertRaisesRegex(ValueError, "Linux service container"):
                workflow.auto_build(self.fixture, self.candidate, self.root / "o", "hello E3")

    def test_non_positive_timeout_rejected(self):
        with self.assertRaisesRegex(ValueError, "Timeouts must be positive"):
            self.run_flow(timeout=0)

    def test_missing_fixture_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            self.run_flow(fixture=self.root / "nope")

    def test_missing_candidate_rejected(self):
        with self.assertRaisesRegex(ValueError, "does not exist"):
            self.run_flow(candidate=self.root / "nope")

    def test_output_inside_fixture_rejected(self):
        with self.assertRaisesRegex(ValueError, "outside fixture"):
            self.run_flow(output=self.fixture / "nested")

    def test_nonempty_output_rejected(self):
        out = self.root / "output"
        out.mkdir()
        (out / "stale.txt").write_text("x")
        with self.assertRaisesRegex(ValueError, "fresh empty"):
            self.run_flow(output=out)

    def test_symlink_fixture_rejected(self):
        (self.fixture / "link").symlink_to(self.fixture / "main.c")
        with self.assertRaisesRegex(ValueError, "Symlink"):
            self.run_flow()


class Round2AndInspectTests(BuildFlowTestCase):
    def test_candidate_build_timeout_is_terminal(self):
        report = self.run_flow(mode="round2-timeout")
        self.assertEqual(report["status"], "TIMED_OUT")
        self.assertEqual(len(report["attempts"]), 2)
        self.assertNotIn("build_exit_code", report["attempts"][1])
        self.assertNotIn("verification", report)

    def test_image_inspect_failure_stops_before_verification(self):
        report = self.run_flow(mode="inspect-fail")
        self.assertEqual(report["status"], "FAILED")
        self.assertIn("Cannot inspect", report["error"])
        self.assertNotIn("image_id", report["attempts"][1])
        self.assertNotIn("verification", report)

    def test_image_inspect_timeout_is_terminal(self):
        report = self.run_flow(mode="inspect-timeout")
        self.assertEqual(report["status"], "TIMED_OUT")
        self.assertNotIn("verification", report)


class SavedArtifactTests(BuildFlowTestCase):
    def test_both_dockerfiles_and_logs_are_saved(self):
        report = self.run_flow(mode="ok")
        self.assertEqual(report["status"], "SUCCEEDED")
        out = self.root / "output"
        baseline = workflow.prepare_candidate(BASE, CANDIDATE)
        self.assertEqual((out / "iter-01/Dockerfile").read_text(), baseline)
        self.assertEqual((out / "iter-02/Dockerfile").read_text(), CANDIDATE)
        self.assertIn(MISSING_MAKE_LOG, (out / "iter-01/build-stderr.log").read_text())
        self.assertTrue((out / "iter-01/build-stdout.log").exists())
        self.assertTrue((out / "iter-02/build-stdout.log").exists())
        image_id = json.loads((out / "iter-02/image-inspect.json").read_text())[0]["Id"]
        self.assertEqual(image_id, IMAGE)
        self.assertEqual(report["attempts"][1]["image_id"], IMAGE)


class ClassifyFailureVariantTests(unittest.TestCase):
    def test_command_not_found_variant(self):
        self.assertEqual(workflow.classify_failure("/bin/sh: 1: make: command not found"),
                         "MISSING_MAKE")

    def test_infrastructure_connection_reset(self):
        self.assertEqual(workflow.classify_failure("Get https://...: read tcp ...: connection reset by peer"),
                         "INFRASTRUCTURE")

    def test_infrastructure_no_such_host(self):
        self.assertEqual(workflow.classify_failure("dial tcp: lookup registry: no such host"),
                         "INFRASTRUCTURE")

    def test_infrastructure_failed_request(self):
        self.assertEqual(workflow.classify_failure("failed to do request: Head ...: EOF"),
                         "INFRASTRUCTURE")


if __name__ == "__main__":
    unittest.main()
