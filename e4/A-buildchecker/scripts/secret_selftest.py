#!/usr/bin/env python3
"""Use a disposable Git repository to verify fake-key detection and cleanup."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile


def selftest():
    scanner = Path(__file__).with_name("secret_scan.py")
    with tempfile.TemporaryDirectory(prefix="e4-secret-selftest-") as directory:
        root = Path(directory)
        subprocess.run(["git", "init", "-q", str(root)], check=True, capture_output=True)
        # Split literals keep this test source free of token-shaped strings.
        value = "sk-" + "fakefixture01234567890123456789"
        candidate = root / "fake-credential.txt"
        candidate.write_text(value + "\n", encoding="utf-8")
        def scan():
            return subprocess.run([sys.executable, str(scanner), str(root)], capture_output=True,
                                  text=True, encoding="utf-8", errors="replace", timeout=60)
        detected = scan()
        subprocess.run(["git", "add", candidate.name], cwd=root, check=True, capture_output=True)
        staged = scan()
        subprocess.run(["git", "rm", "--cached", "-q", candidate.name], cwd=root,
                       check=True, capture_output=True)
        candidate.unlink()
        cleaned = scan()
        status = subprocess.check_output(["git", "status", "--porcelain"], cwd=root, text=True)
        masked = value not in detected.stdout + detected.stderr + staged.stdout + staged.stderr
        result = {"untracked_detection_exit": detected.returncode, "staged_detection_exit": staged.returncode,
                  "cleanup_scan_exit": cleaned.returncode, "value_masked": masked,
                  "worktree_clean": not status.strip()}
        result["passed"] = (detected.returncode == staged.returncode == 1 and cleaned.returncode == 0
                            and masked and result["worktree_clean"])
        return result


if __name__ == "__main__":
    try:
        result = selftest()
    except (OSError, subprocess.SubprocessError) as error:
        result = {"passed": False, "error": type(error).__name__}
    print(json.dumps(result, sort_keys=True))
    raise SystemExit(0 if result["passed"] else 1)
