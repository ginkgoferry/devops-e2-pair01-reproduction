#!/usr/bin/env python3
"""Validate the compact E2 contract examples."""

import json
import sys
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent


def read_json(name):
    with (ROOT / name).open(encoding="utf-8") as stream:
        return json.load(stream)


def semantic_error_code(document):
    """Return the agreed contract error code for cross-field mismatches."""
    job_type = document.get("job_type")
    job_input = document.get("input", {})

    if job_type == "INCREMENTAL_CHECK":
        baseline = job_input.get("baseline", {})
        if baseline.get("commit") != job_input.get("base_commit"):
            return "BASELINE_2002"
        if baseline.get("configuration_id") != job_input.get("configuration_id"):
            return "CONFIG_2003"

    if job_type == "REPAIR":
        repository = job_input.get("repository", {})
        finding = job_input.get("finding", {})
        if finding.get("commit") != repository.get("commit"):
            return "VALIDATION_1001"
        if finding.get("configuration_id") != job_input.get("configuration_id"):
            return "CONFIG_2003"

    return None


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
            elif semantic_error_code(document):
                failures.append(
                    f"{section}[{index}] failed semantic validation: "
                    f"{semantic_error_code(document)}"
                )
            else:
                print(f"PASS {section}[{index}] {document['job_type']}")

    for index, case in enumerate(examples["invalid_requests"], start=1):
        schema_errors = list(validator.iter_errors(case["request"]))
        mode = case.get("validation_mode", "schema")
        if mode == "schema" and schema_errors:
            print(
                f"PASS invalid_requests[{index}] rejected by schema: "
                f"{case['name']} ({case['expected_error_code']})"
            )
        elif mode == "semantic" and not schema_errors:
            actual_code = semantic_error_code(case["request"])
            if actual_code == case["expected_error_code"]:
                print(
                    f"PASS invalid_requests[{index}] rejected semantically: "
                    f"{case['name']} ({actual_code})"
                )
            else:
                failures.append(
                    f"invalid_requests[{index}] expected {case['expected_error_code']}, "
                    f"got {actual_code}: {case['name']}"
                )
        else:
            failures.append(
                f"invalid_requests[{index}] was not rejected by {mode}: {case['name']}"
            )

    full_response = next(item for item in examples["valid_responses"] if item["job_type"] == "FULL_CHECK")
    if full_response["status"] == "SUCCEEDED" and full_response["output"].get("findings"):
        print("PASS MD finding is represented as a successful analysis result")
    else:
        failures.append("FULL_CHECK must show that findings do not mean execution failure")

    finding_types = {item["type"] for item in full_response["output"]["findings"]}
    if finding_types == {"MISSING", "REDUNDANT"}:
        print("PASS FULL_CHECK findings distinguish MD and RD")
    else:
        failures.append("FULL_CHECK example must contain both MISSING and REDUNDANT")

    broken_full_response = deepcopy(full_response)
    broken_full_response["output"].pop("actual_graph_uri")
    if list(validator.iter_errors(broken_full_response)):
        print("PASS malformed FULL_CHECK output is rejected")
    else:
        failures.append("FULL_CHECK output fields are not enforced")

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
