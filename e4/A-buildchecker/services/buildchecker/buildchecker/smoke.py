import re
import shutil
import subprocess
import tempfile
from pathlib import Path


def evaluate(make_code, app_code, app_output, trace_text):
    match = next((line for line in trace_text.splitlines() if re.search(
        r'openat\([^\n]*"(?:[^"\n]*/)?config\.h",[^\n]*\)\s*=\s*\d+', line)), None)
    return {
        "make_exit": make_code,
        "make_exit_code": make_code,
        "app_exit": app_code,
        "app_exit_code": app_code,
        "app_output": app_output.strip(),
        "config_h_opened": bool(match),
        "trace_match": match,
        "passed": make_code == 0 and app_code == 0 and app_output.strip() == "1" and bool(match),
    }


def run_smoke(fixture, trace_out=None, timeout=60):
    fixture = Path(fixture).resolve()
    required = ["Makefile", "main.c", "config.h", "unused.h"]
    missing = [name for name in required if not (fixture / name).is_file()]
    if missing:
        return {"passed": False, "error": "missing fixture files", "missing": missing}
    if timeout <= 0:
        return {"passed": False, "error": "timeout must be positive"}

    try:
        with tempfile.TemporaryDirectory(prefix="buildchecker-smoke-") as directory:
            work = Path(directory) / "fixture"
            work.mkdir()
            for name in required:
                shutil.copy2(fixture / name, work / name)
            requested = Path(trace_out).resolve() if trace_out else Path(directory) / "trace.log"
            requested.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation rejects stale evidence rather than reusing old traces.
            with requested.open("x", encoding="utf-8"):
                pass
            make = subprocess.run(
                ["strace", "-f", "-e", "trace=openat", "-o", str(requested), "make"],
                cwd=work, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout,
            )
            app = subprocess.run(
                [str(work / "app")], cwd=work, capture_output=True, text=True,
                encoding="utf-8", errors="replace", timeout=timeout,
            ) if make.returncode == 0 else subprocess.CompletedProcess([], 127, "", "build failed")
            trace = requested.read_text(encoding="utf-8", errors="replace") if requested.is_file() else ""
            result = evaluate(make.returncode, app.returncode, app.stdout, trace)
            result.update({"fixture": str(fixture), "trace_file": str(trace_out) if trace_out else "temporary",
                           "make_stdout": make.stdout, "make_stderr": make.stderr,
                           "app_stdout": app.stdout, "app_stderr": app.stderr})
            if trace_out:
                for name, content in (("make.stdout.log", make.stdout), ("make.stderr.log", make.stderr),
                                      ("app.stdout.log", app.stdout), ("app.stderr.log", app.stderr)):
                    (requested.parent / name).write_text(content, encoding="utf-8")
            return result
    except subprocess.TimeoutExpired:
        return {"passed": False, "error": "smoke timeout", "timeout_seconds": timeout}
    except OSError as error:
        return {"passed": False, "error": f"cannot execute smoke: {type(error).__name__}"}
