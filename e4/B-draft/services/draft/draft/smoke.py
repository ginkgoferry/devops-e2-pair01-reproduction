"""E4 冒烟测试：确认容器内的 docker 命令能通过挂载的 docker.sock 使用宿主机 Docker。

做法：构建 E3 的 Dockerfile.broken。它应当失败（基础镜像里没有 make），
冒烟测试检查的是“能构建、能拿到完整失败日志和退出码”，而不是构建成功。
这不是 DRAFT 的修复循环；错误定位、提示与候选选择是 E5/E6 的内容。
"""
from dataclasses import dataclass
import re
import subprocess
import time


MAKE_NOT_FOUND_RE = re.compile(
    r"(?:^|\s)/(?:usr/)?bin/(?:ba)?sh:"
    r"(?:\s+(?:line\s+)?\d+:)?\s+make:\s+(?:command\s+)?not found\s*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class CommandResult:
    exit_code: int
    output: str
    timed_out: bool = False


def _text(value):
    if value is None:
        return ""
    if isinstance(value, bytes):
        return value.decode(errors="replace")
    return value


def run(cmd, timeout=600):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        return CommandResult(p.returncode, (p.stdout or "") + (p.stderr or ""))
    except FileNotFoundError as e:
        return CommandResult(127, str(e))
    except subprocess.TimeoutExpired as e:
        output = _text(e.stdout) + _text(e.stderr)
        output += f"\ncommand timed out after {timeout} seconds"
        return CommandResult(124, output.strip(), timed_out=True)


def _find_make_not_found(lines):
    return next((line.strip() for line in lines if MAKE_NOT_FOUND_RE.search(line)), None)


def run_smoke(fixture, tag, timeout=540):
    version = run(["docker", "version", "--format", "{{.Server.Version}}"], timeout=30)
    if version.exit_code != 0:
        reason = "docker_version_timeout" if version.timed_out else "docker_unavailable"
        return {
            "fixture": fixture,
            "docker_server": None,
            "build_exit_code": None,
            "build_timed_out": False,
            "build_timeout_seconds": timeout,
            "log_tail": [],
            "make_error_line": None,
            "make_not_found": False,
            "passed": False,
            "failure_reason": reason,
            "error": version.output.strip(),
            "hint": "检查 compose.yaml 是否挂载 /var/run/docker.sock，以及 DOCKER_GID 是否正确（make build 会自动设置）",
        }

    start = time.time()
    build = run(
        ["docker", "build", "--progress=plain", "-f", f"{fixture}/Dockerfile.broken", "-t", tag, fixture],
        timeout=timeout,
    )
    lines = build.output.strip().splitlines()
    make_error_line = _find_make_not_found(lines)
    if build.timed_out:
        failure_reason = "build_timeout"
    elif build.exit_code == 0:
        failure_reason = "build_unexpectedly_succeeded"
    elif make_error_line is None:
        failure_reason = "unexpected_build_failure"
    else:
        failure_reason = None

    return {
        "fixture": fixture,
        "docker_server": version.output.strip(),
        "build_exit_code": build.exit_code,
        "build_timed_out": build.timed_out,
        "build_timeout_seconds": timeout,
        "build_seconds": round(time.time() - start, 1),
        "log_tail": lines[-8:],
        "make_error_line": make_error_line,
        "make_not_found": make_error_line is not None,
        "passed": failure_reason is None,
        "failure_reason": failure_reason,
        "note": "E4 只验证构建链路；E5 须重新保存完整原始构建日志及退出码",
    }
