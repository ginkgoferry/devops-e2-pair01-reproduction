import unittest

from draft.autobuild import prepare_candidate


BASE = """FROM python:3.13-slim
WORKDIR /work
COPY main.c Makefile ./
RUN make
CMD [\"./hello\"]
"""
PIN = "FROM python:3.13-slim@sha256:" + "a" * 64


class E7CandidateBoundaryTests(unittest.TestCase):
    def test_multi_stage_candidate_is_rejected_before_build(self):
        candidate = BASE.replace("FROM python:3.13-slim", PIN)
        candidate = candidate.replace(
            "WORKDIR /work",
            "FROM debian:stable-slim\nWORKDIR /work",
        )
        with self.assertRaisesRegex(ValueError, "single-stage"):
            prepare_candidate(BASE, candidate)


if __name__ == "__main__":
    unittest.main()
