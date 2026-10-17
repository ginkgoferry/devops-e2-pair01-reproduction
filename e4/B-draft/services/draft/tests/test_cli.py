"""E4 骨架的单元测试。E5/E6 实现方法后，在这里继续添加测试。"""
import json
import subprocess

import pytest

from draft import __version__
from draft.cli import build_parser, main
from draft.smoke import CommandResult


def test_version(capsys):
    assert main(["version"]) == 0
    assert capsys.readouterr().out.strip() == f"draft {__version__}"


def test_smoke_defaults():
    args = build_parser().parse_args(["smoke"])
    assert args.fixture == "fixtures/draft"
    assert args.tag == "e4-smoke-broken:latest"
    assert args.timeout == 540


def test_smoke_reports_missing_docker(monkeypatch):
    from draft import smoke

    monkeypatch.setattr(smoke, "run", lambda cmd, timeout=600: CommandResult(127, "docker: not found"))
    result = smoke.run_smoke("fixtures/draft", "t")
    assert result["passed"] is False
    assert result["failure_reason"] == "docker_unavailable"
    assert result["build_exit_code"] is None
    assert "docker.sock" in result["hint"]


def test_smoke_reports_docker_version_timeout(monkeypatch):
    from draft import smoke

    monkeypatch.setattr(
        smoke,
        "run",
        lambda cmd, timeout=600: CommandResult(124, "version timed out", timed_out=True),
    )
    result = smoke.run_smoke("fixtures/draft", "t")
    assert result["passed"] is False
    assert result["failure_reason"] == "docker_version_timeout"


def test_smoke_accepts_only_expected_build_failure(monkeypatch):
    from draft import smoke

    def fake_run(cmd, timeout=600):
        if cmd[:2] == ["docker", "version"]:
            return CommandResult(0, "29.1.3")
        log = "/bin/sh: 1: make: not found\n" + "\n".join(f"later line {i}" for i in range(10))
        return CommandResult(1, log)

    monkeypatch.setattr(smoke, "run", fake_run)
    result = smoke.run_smoke("fixtures/draft", "e4-smoke-broken:test")
    assert result["passed"] is True
    assert result["failure_reason"] is None
    assert result["build_exit_code"] == 1
    assert result["build_timed_out"] is False
    assert result["make_error_line"] == "/bin/sh: 1: make: not found"
    assert all("make: not found" not in line for line in result["log_tail"])


def test_smoke_rejects_echoed_make_error(monkeypatch):
    from draft import smoke

    def fake_run(cmd, timeout=600):
        if cmd[:2] == ["docker", "version"]:
            return CommandResult(0, "29.1.3")
        return CommandResult(
            1,
            '#6 [3/3] RUN echo "make: not found" && exit 42\n'
            "#6 0.100 make: not found\n"
            "ERROR: process did not complete successfully: exit code: 42",
        )

    monkeypatch.setattr(smoke, "run", fake_run)
    result = smoke.run_smoke("fixtures/draft", "e4-smoke-broken:test")
    assert result["passed"] is False
    assert result["failure_reason"] == "unexpected_build_failure"
    assert result["make_error_line"] is None
    assert result["make_not_found"] is False


@pytest.mark.parametrize(
    "line",
    [
        "#7 0.267 /bin/sh: 1: make: not found",
        "/bin/sh: make: not found",
        "/usr/bin/bash: line 1: make: command not found",
    ],
)
def test_smoke_accepts_shell_make_not_found_variants(monkeypatch, line):
    from draft import smoke

    results = iter([CommandResult(0, "29.1.3"), CommandResult(1, line)])
    monkeypatch.setattr(smoke, "run", lambda cmd, timeout=600: next(results))
    result = smoke.run_smoke("fixtures/draft", "t")
    assert result["passed"] is True
    assert result["make_error_line"] == line


@pytest.mark.parametrize(
    ("build", "reason"),
    [
        (CommandResult(0, "Successfully built image"), "build_unexpectedly_succeeded"),
        (CommandResult(1, "COPY failed: main.c not found"), "unexpected_build_failure"),
        (CommandResult(124, "/bin/sh: 1: make: not found", timed_out=True), "build_timeout"),
    ],
)
def test_smoke_rejects_wrong_outcomes(monkeypatch, build, reason):
    from draft import smoke

    results = iter([CommandResult(0, "29.1.3"), build])
    monkeypatch.setattr(smoke, "run", lambda cmd, timeout=600: next(results))
    result = smoke.run_smoke("fixtures/draft", "t", timeout=12)
    assert result["passed"] is False
    assert result["failure_reason"] == reason
    assert result["build_timeout_seconds"] == 12


def test_run_converts_timeout_to_result(monkeypatch):
    from draft import smoke

    def time_out(*args, **kwargs):
        raise subprocess.TimeoutExpired(args[0], kwargs["timeout"], output=b"partial stdout\n", stderr="partial stderr")

    monkeypatch.setattr(smoke.subprocess, "run", time_out)
    result = smoke.run(["docker", "build"], timeout=3)
    assert result.exit_code == 124
    assert result.timed_out is True
    assert "partial stdout" in result.output
    assert "partial stderr" in result.output
    assert "timed out after 3 seconds" in result.output


def test_cli_returns_nonzero_and_prints_failure_json(monkeypatch, capsys):
    from draft import cli

    monkeypatch.setattr(
        cli,
        "run_smoke",
        lambda fixture, tag, timeout: {"passed": False, "failure_reason": "unexpected_build_failure"},
    )
    assert main(["smoke", "--timeout", "9"]) == 1
    assert json.loads(capsys.readouterr().out)["failure_reason"] == "unexpected_build_failure"


def test_cli_rejects_non_positive_timeout():
    with pytest.raises(SystemExit):
        build_parser().parse_args(["smoke", "--timeout", "0"])
