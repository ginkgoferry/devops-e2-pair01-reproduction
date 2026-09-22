#!/usr/bin/env python3
"""Validate the compact E2 contract examples."""

import json
import sys
from copy import deepcopy
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parent
ARTIFACT_PREFIX = "artifact://pair01/"


def read_json(name):
    with (ROOT / name).open(encoding="utf-8") as stream:
        return json.load(stream)


def artifact_path(uri):
    """Resolve a pair01 Artifact URI without allowing it to escape the repo."""
    if not uri.startswith(ARTIFACT_PREFIX):
        return None
    candidate = (ROOT / uri.removeprefix(ARTIFACT_PREFIX)).resolve()
    if not candidate.is_relative_to(ROOT) or not candidate.is_file():
        return None
    return candidate


def read_artifact(uri):
    path = artifact_path(uri)
    if path is None:
        raise ValueError(f"unreadable Artifact URI: {uri}")
    with path.open(encoding="utf-8") as stream:
        return json.load(stream)


def validate_full_check_artifacts(full_response, artifact_validator):
    """Check the readable BuildChecker bundle and its cross-file identities."""
    failures = []
    output = full_response["output"]
    expected = {
        "actual_graph_uri": "ACTUAL_GRAPH",
        "declared_graph_uri": "DECLARED_GRAPH",
        "error_report_uri": "ERROR_REPORT",
    }
    loaded = {}

    for field, artifact_type in expected.items():
        uri = output[field]
        try:
            artifact = read_artifact(uri)
        except (ValueError, OSError, json.JSONDecodeError) as error:
            failures.append(str(error))
            continue

        errors = list(artifact_validator.iter_errors(artifact))
        if errors:
            failures.append(f"{uri} failed Artifact Schema: {errors[0].message}")
            continue
        if artifact["artifact_type"] != artifact_type:
            failures.append(f"{uri} has type {artifact['artifact_type']}, expected {artifact_type}")
        if artifact["producer_job_id"] != full_response["job_id"]:
            failures.append(f"{uri} producer_job_id does not match FULL_CHECK job_id")
        if artifact["repository"] != full_response["input"]["repository"]:
            failures.append(f"{uri} repository does not match FULL_CHECK input")
        if artifact["configuration_id"] != full_response["input"]["configuration_id"]:
            failures.append(f"{uri} configuration does not match FULL_CHECK input")
        loaded[field] = artifact

    if len(loaded) != len(expected):
        return failures

    report_findings = loaded["error_report_uri"]["findings"]
    if report_findings != output["findings"]:
        failures.append("ERROR_REPORT findings do not match FULL_CHECK output findings")

    evidence_uris = {finding["evidence_uri"] for finding in output["findings"]}
    graph_evidence_uris = {
        edge["evidence_uri"]
        for key in ("actual_graph_uri", "declared_graph_uri")
        for edge in loaded[key]["graph"]["edges"]
        if "evidence_uri" in edge
    }
    if evidence_uris != graph_evidence_uris:
        failures.append("graph evidence references do not match FULL_CHECK findings")

    for finding in output["findings"]:
        uri = finding["evidence_uri"]
        try:
            evidence = read_artifact(uri)
        except (ValueError, OSError, json.JSONDecodeError) as error:
            failures.append(str(error))
            continue
        errors = list(artifact_validator.iter_errors(evidence))
        if errors:
            failures.append(f"{uri} failed Artifact Schema: {errors[0].message}")
        elif evidence["artifact_type"] != "FINDING_EVIDENCE":
            failures.append(f"{uri} is not FINDING_EVIDENCE")
        elif evidence["finding_id"] != finding["finding_id"]:
            failures.append(f"{uri} finding_id does not match its finding")
        elif evidence["repository"] != full_response["input"]["repository"]:
            failures.append(f"{uri} repository does not match FULL_CHECK input")
        elif evidence["configuration_id"] != full_response["input"]["configuration_id"]:
            failures.append(f"{uri} configuration does not match FULL_CHECK input")

    for key in ("actual_graph_uri", "declared_graph_uri"):
        graph = loaded[key]["graph"]
        node_ids = {node["id"] for node in graph["nodes"]}
        if len(node_ids) != len(graph["nodes"]):
            failures.append(f"{output[key]} contains duplicate graph node ids")
        for edge in graph["edges"]:
            if edge["source"] not in node_ids or edge["target"] not in node_ids:
                failures.append(f"{output[key]} contains an edge with an unknown node")

    return failures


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
    artifact_schema = read_json("artifact.schema.json")
    examples = read_json("contract-examples.json")
    Draft202012Validator.check_schema(schema)
    Draft202012Validator.check_schema(artifact_schema)
    validator = Draft202012Validator(schema, format_checker=FormatChecker())
    artifact_validator = Draft202012Validator(
        artifact_schema, format_checker=FormatChecker()
    )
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

    artifact_failures = validate_full_check_artifacts(
        full_response, artifact_validator
    )
    if artifact_failures:
        failures.extend(artifact_failures)
    else:
        print("PASS FULL_CHECK Artifact bundle is readable and internally consistent")

    artifact_uri = examples["artifact_example"]["uri"]
    resolved_artifact_path = artifact_path(artifact_uri)
    if resolved_artifact_path is not None:
        print(f"PASS artifact URI is readable: {artifact_uri}")
        artifact_example = examples["artifact_example"]
        artifact_document = read_artifact(artifact_uri)
        identity_pairs = {
            "artifact_id": "artifact_id",
            "type": "artifact_type",
            "producer_job_id": "producer_job_id",
            "commit": None,
            "configuration_id": "configuration_id",
        }
        for example_field, document_field in identity_pairs.items():
            document_value = (
                artifact_document["repository"]["commit"]
                if example_field == "commit"
                else artifact_document[document_field]
            )
            if artifact_example[example_field] != document_value:
                failures.append(
                    f"artifact_example {example_field} does not match its file"
                )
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
