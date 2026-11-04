"""Keep the E4 smoke interface and add the E6 full-check command."""
import argparse
import json
from pathlib import Path

from . import __version__
from .fullcheck import full_check
from .smoke import run_smoke


def parser():
    ap = argparse.ArgumentParser(description="BuildChecker E6 teaching detector")
    ap.add_argument("--version", action="version", version=f"buildchecker {__version__}")
    sub = ap.add_subparsers(dest="command")
    smoke = sub.add_parser("smoke")
    smoke.add_argument("--fixture", type=Path, default=Path("fixtures/md-rd"))
    smoke.add_argument("--trace-out", type=Path)
    smoke.add_argument("--timeout", type=int, default=60)
    full = sub.add_parser("full-check")
    full.add_argument("--fixture", type=Path, default=Path("fixtures/md-rd"))
    full.add_argument("--out", type=Path, required=True)
    full.add_argument("--timeout", type=int, default=120)
    full.add_argument("--fail-on-findings", action="store_true")
    return ap


def main(argv=None):
    ap = parser()
    args = ap.parse_args(argv)
    if args.command is None:
        ap.print_help()
        return 0
    if args.command == "smoke":
        result = run_smoke(args.fixture, args.trace_out, args.timeout)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0 if result["passed"] else 1
    if args.timeout <= 0:
        ap.error("--timeout must be positive")
    try:
        result = full_check(args.fixture, args.out, timeout=args.timeout)
    except (ValueError, OSError) as exc:
        print(json.dumps({"status": "FAILED", "error": str(exc)}, ensure_ascii=False))
        return 1
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return int(result["status"] != "SUCCEEDED" or
               bool(args.fail_on_findings and result["findings"]))
