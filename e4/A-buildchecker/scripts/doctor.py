#!/usr/bin/env python3
"""A组 E4 Linux/Docker/Git 环境自检。"""
import argparse
import json
import math
import os
import platform
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_MIN = {"cpus": 2, "mem_gib": 3.5, "disk_gib": 40}
RECOMMENDED = {"cpus": 4, "mem_gib": 8, "disk_gib": 100}
TOOLS = [
    ("docker", ["docker", "version", "--format", "{{.Server.Version}}"]),
    ("compose", ["docker", "compose", "version", "--short"]),
    ("buildx", ["docker", "buildx", "version"]),
    ("git", ["git", "--version"]),
    ("make", ["make", "--version"]),
    ("bash", ["bash", "--version"]),
    ("timeout", ["timeout", "--version"]),
    ("python3", ["python3", "--version"]),
]


def command(args):
    try:
        done = subprocess.run(args, capture_output=True, text=True, timeout=30)
        return done.returncode, (done.stdout or done.stderr).strip()
    except (OSError, subprocess.TimeoutExpired) as error:
        return 127, type(error).__name__


def memory_gib():
    try:
        value = int(re.search(r"MemTotal:\s+(\d+)", Path("/proc/meminfo").read_text()).group(1))
        return round(value / 1024 / 1024, 1)
    except (OSError, AttributeError):
        return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--min-mem-gib", type=float, default=DEFAULT_MIN["mem_gib"])
    ap.add_argument("--local-validation", action="store_true", help="Local Docker check; does not satisfy server or member acceptance")
    args = ap.parse_args()
    if not math.isfinite(args.min_mem_gib) or args.min_mem_gib <= 0:
        ap.error("--min-mem-gib 必须是有限正数")

    disk = shutil.disk_usage("/var/lib/docker" if os.path.isdir("/var/lib/docker") else "/")
    spec = {"cpus": os.cpu_count(), "mem_gib": memory_gib(), "disk_gib": round(disk.free / 2**30, 1)}
    minimum = dict(DEFAULT_MIN, mem_gib=args.min_mem_gib)
    result = {
        "time": datetime.now(timezone.utc).isoformat(), "hostname": platform.node(),
        "os": platform.platform(), "kernel": platform.release(), "arch": platform.machine(),
        "spec": spec, "tools": {}, "problems": [], "warnings": [],
        "verification_scope": "LOCAL_ONLY" if args.local_validation else "COURSE_SERVER",
        "resource_policy": {"default_min_mem_gib": DEFAULT_MIN["mem_gib"],
                            "effective_min_mem_gib": args.min_mem_gib,
                            "adapted": args.min_mem_gib != DEFAULT_MIN["mem_gib"]},
    }
    if platform.system() != "Linux":
        result["problems"].append("不是 Linux：正式证据必须在课程 Linux 服务器生成")
    for name, low in minimum.items():
        value = spec[name]
        if value is None or value < low:
            result["problems"].append(f"{name}={value} 低于或无法确认最低要求 {low}")
        elif value < RECOMMENDED[name]:
            result["warnings"].append(f"{name}={value} 低于建议值 {RECOMMENDED[name]}")
    if result["resource_policy"]["adapted"]:
        result["warnings"].append("使用显式低内存适配，不等同于默认资源配置验收")

    for name, args_ in TOOLS:
        code, output = command(args_)
        result["tools"][name] = output.splitlines()[0] if code == 0 and output else None
        if code:
            result["problems"].append(f"{name} 不可用")
    _, name = command(["git", "config", "--local", "user.name"])
    _, email = command(["git", "config", "--local", "user.email"])
    result["git"] = {"user.name": name or None, "user.email": email or None}
    if not re.fullmatch(r"[A-Za-z]{0,3}\d{6,12}", name or "") or not email:
        target = "warnings" if args.local_validation else "problems"
        result[target].append("请在本仓库用 git config（不加 --global）设置学号和邮箱")
    mirror_code, mirrors = command(["docker", "info", "--format", "{{json .RegistryConfig.Mirrors}}"])
    result["registry_mirrors"] = mirrors if mirror_code == 0 else None

    if args.local_validation:
        result["warnings"].append("仅本地Docker验证；服务器、学号身份与另一名组员复跑仍需独立验收")
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        path = Path(args.out)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text + "\n", encoding="utf-8")
    print(text)
    print("\n环境自检：" + ("通过" if not result["problems"] else f"{len(result['problems'])} 个必需项未满足"))
    raise SystemExit(1 if result["problems"] else 0)


if __name__ == "__main__":
    main()
