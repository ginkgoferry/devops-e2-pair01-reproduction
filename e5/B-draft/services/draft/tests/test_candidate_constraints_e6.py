import unittest

from draft.autobuild import prepare_candidate


BASE = """FROM python:3.13-slim
WORKDIR /work
COPY main.c Makefile ./
RUN make
CMD [\"./hello\"]
"""
PIN = "FROM python:3.13-slim@sha256:" + "a" * 64


class E6CandidateConstraintTests(unittest.TestCase):
    def test_candidate_without_run_make_is_rejected_before_build(self):
        candidate = BASE.replace("FROM python:3.13-slim", PIN)
        candidate = candidate.replace("RUN make\n", "")
        candidate = candidate.replace(
            "CMD [\"./hello\"]",
            "RUN apt-get install -y build-essential\nCMD [\"./hello\"]",
        )

        with self.assertRaisesRegex(ValueError, "required project/build/runtime instructions|omitted instructions"):
            prepare_candidate(BASE, candidate)


if __name__ == "__main__":
    unittest.main()
