import argparse
import json
from pathlib import Path

from . import __version__
from .smoke import run_smoke


def parser():
    ap = argparse.ArgumentParser(description="BuildChecker E4 reproducible service skeleton")
    ap.add_argument("--version", action="version", version=f"buildchecker {__version__}")
    sub = ap.add_subparsers(dest="command")
    smoke = sub.add_parser("smoke", help="run the fixed make/strace smoke fixture")
    smoke.add_argument("--fixture", type=Path, default=Path("fixtures/md-rd"))
    smoke.add_argument("--trace-out", type=Path)
    smoke.add_argument("--timeout", type=int, default=60)
    return ap


def main(argv=None):
    ap = parser()
    args = ap.parse_args(argv)
    if args.command != "smoke":
        ap.print_help()
        return 0
    result = run_smoke(args.fixture, args.trace_out, args.timeout)
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return 0 if result["passed"] else 1
