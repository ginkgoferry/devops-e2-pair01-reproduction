#!/usr/bin/env python3
"""Validate the compact E2 contract examples."""

import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent


def read_json(name):
    with (ROOT / name).open(encoding="utf-8") as stream:
        return json.load(stream)


def main():
    schema = read_json("task.schema.json")
    examples = read_json("contract-examples.json")
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    failures = []

    for section in ("valid_requests", "valid_responses"):
        for index, document in enumerate(examples[section], start=1):
            errors = list(validator.iter_errors(document))
            if errors:
                failures.append(f"{section}[{index}] failed: {errors[0].message}")
            else:
                print(f"PASS {section}[{index}] {document['job_type']}")

    for index, case in enumerate(examples["invalid_requests"], start=1):
        if list(validator.iter_errors(case["request"])):
            print(f"PASS invalid_requests[{index}] rejected: {case['name']}")
        else:
            failures.append(f"invalid_requests[{index}] was accepted: {case['name']}")

    full_response = next(item for item in examples["valid_responses"] if item["job_type"] == "FULL_CHECK")
    if full_response["status"] == "SUCCEEDED" and full_response["output"].get("findings"):
        print("PASS MD finding is represented as a successful analysis result")
    else:
        failures.append("FULL_CHECK must show that findings do not mean execution failure")

    artifact_uri = examples["artifact_example"]["uri"]
    prefix = "artifact://pair01/"
    artifact_path = ROOT / artifact_uri.removeprefix(prefix)
    if artifact_uri.startswith(prefix) and artifact_path.is_file():
        print(f"PASS artifact URI is readable: {artifact_uri}")
    else:
        failures.append(f"artifact URI cannot be read: {artifact_uri}")

    if failures:
        print("\nVALIDATION FAILED", file=sys.stderr)
        for failure in failures:
            print(f"- {failure}", file=sys.stderr)
        return 1

    print("\nAll PPT-required contract checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
