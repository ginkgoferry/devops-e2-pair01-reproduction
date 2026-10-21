#!/usr/bin/env python3
"""E4 密钥泄露检查：仓库文件、Git 历史、镜像层三处。

用法：
  python3 scripts/secret_scan.py [目录]                 # 扫描已跟踪及未忽略的新文件
  python3 scripts/secret_scan.py . --history            # 另外扫描全部 Git 历史
  python3 scripts/secret_scan.py . --image <镜像名>      # 另外扫描 docker history 与镜像环境变量
发现疑似密钥时退出码为 1。输出只显示前 4 位，避免检查本身再泄露一次。
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

PATTERNS = [
    ("LLM/API Key", re.compile(r"\bsk-[A-Za-z0-9_-]{20,}")),
    ("私钥", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("GitHub Token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("密钥赋值", re.compile(r"(?i)\b[\w.-]*(?:api[_-]?key|secret|token|passw(?:or)?d)\b\s*[:=]\s*[\"']?([^\s\"'#,;]{12,})")),
]
PLACEHOLDER = re.compile(r"(?i)replace|your[_-]|example|changeme|xxxx|<[^>]*>|\$\{|\$\(|\*\*\*")
SKIP_DIRS = {".git", "work", "__pycache__", ".venv", "node_modules"}


def mask(s):
    return s[:4] + "***" if len(s) > 4 else "***"


def scan_text(text, where):
    hits = []
    for n, line in enumerate(text.splitlines(), 1):
        for name, pat in PATTERNS:
            for m in pat.finditer(line):
                value = m.group(m.lastindex or 0)
                if name == "密钥赋值" and PLACEHOLDER.search(value):
                    continue
                hits.append(f"{where}:{n}  {name}  {mask(value)}")
    return hits


def git(root, *args):
    return subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", timeout=60)


def files(root, in_git):
    if in_git:
        p = git(root, "ls-files", "--cached", "--others", "--exclude-standard", "-z")
        if p.returncode != 0:
            raise RuntimeError("无法列出 Git 已跟踪文件")
        return [root / f for f in sorted(set(p.stdout.split("\0"))) if f]
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        out += [Path(dirpath) / f for f in filenames]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root", nargs="?", default=".")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--env-file", help="运行时.env路径；模板位于仓库子目录时使用")
    ap.add_argument("--image")
    ap.add_argument("--evidence", help="scan this run directory, including ignored build/test logs")
    args = ap.parse_args()
    requested_root = Path(args.root).resolve()
    if not requested_root.is_dir():
        raise RuntimeError("扫描目录不存在或不是目录")
    location = git(requested_root, "rev-parse", "--show-toplevel")
    in_git = location.returncode == 0
    root = Path(location.stdout.strip()) if in_git else requested_root
    if args.history and not in_git:
        raise RuntimeError("要求扫描 Git 历史，但扫描目录不是 Git 工作区")
    hits = []

    paths = files(root, in_git)
    for p in paths:
        rel = p.relative_to(root).as_posix()
        if p.name == ".env" or (p.name.startswith(".env.") and p.name != ".env.example"):
            if in_git:
                hits.append(f"{rel}  .env 被 Git 跟踪（应在 .gitignore 中，并立即作废其中的 Key）")
            continue  # 未跟踪的 .env 本来就用于存放密钥，不报
        try:
            if p.stat().st_size > 2_000_000:
                continue
            hits += scan_text(p.read_text(encoding="utf-8", errors="ignore"), rel)
        except FileNotFoundError:
            continue  # 已跟踪但在工作区删除的文件，其旧内容仍由历史扫描覆盖。
        except OSError as e:
            raise RuntimeError(f"无法读取已跟踪文件：{rel}") from e

    if args.evidence:
        evidence = Path(args.evidence).resolve()
        if not evidence.is_dir():
            raise RuntimeError("证据目录不存在，检查未完成")
        for path in evidence.rglob("*"):
            if path.is_file() and not path.is_symlink() and path.stat().st_size <= 2_000_000:
                hits += scan_text(path.read_text(encoding="utf-8", errors="ignore"), "evidence/" + path.relative_to(evidence).as_posix())
    if in_git:
        staged = git(root, "diff", "--cached", "-p", "--no-color")
        if staged.returncode != 0:
            raise RuntimeError("无法读取暂存区，检查未完成")
        hits += scan_text(staged.stdout, "git-index")

    env = Path(args.env_file).resolve() if args.env_file else requested_root / ".env"
    if env.exists() and os.name == "posix" and env.stat().st_mode & 0o077:
        hits.append(".env 权限过宽：执行 chmod 600 .env")

    if args.history and in_git:
        history = git(root, "log", "--all", "-p", "--no-color")
        if history.returncode != 0:
            raise RuntimeError("无法读取 Git 历史，检查未完成")
        hits += scan_text(history.stdout, "git-history")
    if args.image:
        for cmd, where in ((["docker", "history", "--no-trunc", "--format", "{{.CreatedBy}}", args.image], "image-history"),
                           (["docker", "image", "inspect", "--format", "{{range .Config.Env}}{{println .}}{{end}}", args.image], "image-env")):
            p = subprocess.run(cmd, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=60)
            if p.returncode != 0:
                raise RuntimeError(f"无法检查镜像 {args.image} 的 {where}，检查未完成")
            hits += scan_text(p.stdout, where)

    for h in hits:
        print("FOUND  " + h)
    print(f"密钥检查：{'未发现问题' if not hits else f'发现 {len(hits)} 处疑似泄露'}"
          f"（文件 {len(paths)} 个{'，含 Git 历史' if args.history else ''}{'，含镜像 ' + args.image if args.image else ''}）")
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    try:
        main()
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        # 不回显外部命令的 stdout/stderr，避免失败诊断意外输出密钥。
        message = str(error) if isinstance(error, RuntimeError) else type(error).__name__
        print(f"密钥检查未完成：{message}", file=sys.stderr)
        sys.exit(2)
