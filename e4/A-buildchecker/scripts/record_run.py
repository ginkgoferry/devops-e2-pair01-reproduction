#!/usr/bin/env python3
"""记录本次运行的源码版本；只保存状态和摘要，不保存源码或凭据内容。"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess


def git(*args):
    return subprocess.check_output(["git", *args], text=True, encoding="utf-8", errors="replace")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(git("rev-parse", "--show-toplevel").strip())
    changed = git("-C", str(root), "diff", "--name-only", "--no-renames", "-z", "HEAD")
    untracked = git("-C", str(root), "ls-files", "--others", "--exclude-standard", "-z")
    digests = {}
    for name in sorted(set((changed + untracked).split("\0")) - {""}):
        path = root / name
        if path.is_symlink():
            digests[name] = {"symlink": str(path.readlink())}
        elif path.is_file():
            digests[name] = {"sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
        else:
            digests[name] = {"deleted": True}
    record = {
        "time": datetime.now(timezone.utc).isoformat(),
        "commit": git("rev-parse", "HEAD").strip(),
        "worktree_status": git("status", "--porcelain"),
        "changed_inputs": digests,
    }
    output = Path(args.out)
    output.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
