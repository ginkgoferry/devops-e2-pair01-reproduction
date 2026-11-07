"""Boundary tests for E7 fault-injection scenarios (member 2, B-06/B-07).

Covers ``auto_build`` paths that the E5/E6 baselines do not exercise and that
are directly exercised by the two member-2 gate cases:

* ``build-failed``  -> the candidate is rejected *before* any build, or a
  candidate build failure stops before program verification;
* ``runtime-timeout`` -> the runtime container is created, a verify timeout is
  raised, and the saved container ID drives a best-effort ``docker rm -f``
  cleanup that must not crash the workflow even when Docker itself errors.

All Docker invocations are stubbed with a deterministic fake, so the tests run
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
CID = "c" * 64
MISSING_MAKE_LOG = "/bin/sh: 1: make: not found"


class FaultBoundaryTestCase(unittest.TestCase):
    """Shared fixture and a stub ``execute`` driven by a cleanup mode switch."""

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
        self.rm_calls = []

    def tearDown(self):
        self._tmp.cleanup()

    def make_execute(self, cleanup="ok"):
        def fake_execute(argv, stdout, stderr, timeout):
            stdout, stderr = Path(stdout), Path(stderr)
            stdout.write_text("")
            stderr.write_text("")
            if argv[1] == "build":
                if stdout.parent.name == "iter-01":
                    stderr.write_text(MISSING_MAKE_LOG)
                    return 1
                return 0
            if argv[1:3] == ["image", "inspect"]:
                stdout.write_text(json.dumps([{"Id": IMAGE}]))
                return 0
            if argv[1] == "run":
                # Runtime container is created (cidfile written) before the
                # delayed CMD blows the verify budget.
                Path(argv[argv.index("--cidfile") + 1]).write_text(CID)
                raise TimeoutError("stub verify timeout")
            if argv[1] == "rm":
                self.rm_calls.append(argv)
                if cleanup == "fail":
                    raise OSError("stub docker rm failure")
                return 0
            raise AssertionError(f"Unexpected command: {argv}")
        return fake_execute

    def run_flow(self, cleanup="ok"):
        with patch.object(workflow, "os", SimpleNamespace(name="posix")), \
             patch.object(workflow, "execute", self.make_execute(cleanup)):
            return workflow.auto_build(self.fixture, self.candidate,
                                       self.root / "output", "hello E3",
                                       verify_timeout=1)


class RuntimeTimeoutCleanupTests(FaultBoundaryTestCase):
    def test_cleanup_targets_saved_container_id(self):
        report = self.run_flow(cleanup="ok")
        self.assertEqual(report["status"], "TIMED_OUT")
        self.assertEqual(report["error"], "stub verify timeout")
        # The saved cidfile content, not a hard-coded value, drives cleanup.
        self.assertEqual((self.root / "output/verify-container-id.txt").read_text(), CID)
        self.assertTrue(self.rm_calls, "expected a docker rm cleanup")
        self.assertEqual(self.rm_calls[0][-1], CID)
        self.assertEqual(self.rm_calls[0][:3], ["docker", "rm", "-f"])

    def test_cleanup_failure_records_warning_not_crash(self):
        report = self.run_flow(cleanup="fail")
        # A Docker-side cleanup error must not override the real terminal state.
        self.assertEqual(report["status"], "TIMED_OUT")
        self.assertIn("cleanup_warning", report)
        self.assertIn("check saved container ID", report["cleanup_warning"])


class CandidateRejectionBoundaryTests(unittest.TestCase):
    def test_multistage_candidate_rejected(self):
        multi = CANDIDATE + "FROM python:3.13-slim@sha256:" + "d" * 64 + "\n"
        with self.assertRaisesRegex(ValueError, "single-stage"):
            workflow.prepare_candidate(BASE, multi)

    def test_empty_candidate_rejected(self):
        with self.assertRaisesRegex(ValueError, "Empty Dockerfile"):
            workflow.prepare_candidate(BASE, "")

    def test_candidate_without_repair_rejected(self):
        pinned_only = BASE.replace("FROM python:3.13-slim", PIN)
        with self.assertRaisesRegex(ValueError, "supplied no repair"):
            workflow.prepare_candidate(BASE, pinned_only)


if __name__ == "__main__":
    unittest.main()
