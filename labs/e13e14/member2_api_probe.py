"""Submit one E11/E12 job, poll it to terminal, and verify downloaded bytes."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import time
from urllib.error import HTTPError
from urllib.parse import quote, urlsplit
from urllib.request import Request, urlopen


def request_json(url, method, body=None):
    raw = json.dumps(body, ensure_ascii=False).encode() if body is not None else None
    req = Request(url, data=raw, method=method,
                  headers={"Content-Type": "application/json"} if raw is not None else {})
    try:
        with urlopen(req, timeout=30) as response:
            return response.status, response.read(), dict(response.headers)
    except HTTPError as exc:
        return exc.code, exc.read(), dict(exc.headers)


def run(base_url, request_path, key, out, poll_interval=1, timeout=1800):
    parsed = urlsplit(base_url)
    if parsed.scheme not in ("http", "https") or not parsed.netloc or parsed.query or parsed.fragment:
        raise ValueError("API URL must be HTTP(S) origin without query or fragment")
    out = Path(out).resolve()
    out.mkdir(parents=True, exist_ok=False)
    payload = json.loads(Path(request_path).read_text(encoding="utf-8"))
    records = []

    def get(path, label):
        status, raw, headers = request_json(base_url.rstrip("/") + path, "GET")
        record = {"label": label, "method": "GET", "path": path, "status": status,
                  "headers": dict(headers), "body": raw.decode("utf-8", "replace")}
        records.append(record)
        (out / "http-records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")
        return status, raw, headers

    body = {"idempotency_key": key, "input": payload}
    status, raw, headers = request_json(base_url.rstrip("/") + "/v1/jobs", "POST", body)
    records.append({"label": "submit", "method": "POST", "path": "/v1/jobs", "status": status,
                    "headers": dict(headers), "request": body,
                    "body": raw.decode("utf-8", "replace")})
    (out / "http-records.json").write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n")
    if status != 202:
        raise RuntimeError(f"Submission failed: HTTP {status}")
    submitted = json.loads(raw)
    job_id = submitted.get("job_id")
    if not isinstance(job_id, str) or not re.fullmatch(r"job-[A-Za-z0-9-]+", job_id):
        raise RuntimeError("Submission did not return a valid job_id")
    start = time.monotonic()
    while True:
        status, raw, _ = get("/v1/jobs/" + job_id, "poll")
        if status != 200:
            raise RuntimeError(f"Poll failed: HTTP {status}")
        state = json.loads(raw)
        if state.get("status") in ("SUCCEEDED", "FAILED", "TIMED_OUT"):
            break
        if time.monotonic() - start > timeout:
            raise TimeoutError("Job did not reach a terminal state before timeout")
        time.sleep(poll_interval)
    (out / "terminal-state.json").write_text(json.dumps(state, indent=2) + "\n")
    if state["status"] != "SUCCEEDED":
        raise RuntimeError("Job ended " + state["status"] + ": " + json.dumps(state.get("error", {})))
    status, raw, _ = get("/v1/jobs/" + job_id + "/artifacts", "manifest")
    if status != 200:
        raise RuntimeError(f"Manifest failed: HTTP {status}")
    manifest = json.loads(raw)
    if manifest.get("job_id") != job_id or manifest.get("status") != "SUCCEEDED":
        raise RuntimeError("Manifest identity/status does not match submitted job")
    (out / "producer-manifest.json").write_bytes(raw)
    verified = []
    for ref in manifest.get("artifacts", []):
        uri = ref.get("uri", "")
        prefix = f"artifact://{job_id}/"
        if not uri.startswith(prefix):
            raise RuntimeError("Artifact URI belongs to another job")
        name = uri[len(prefix):]
        parts = PurePosixPath(name).parts
        if not name or ".." in parts or ".git" in parts or "\\" in name:
            raise RuntimeError("Unsafe artifact path")
        status, content, headers = get("/v1/jobs/" + job_id + "/files/" + quote(name, safe="/"),
                                       "download:" + name)
        digest = hashlib.sha256(content).hexdigest()
        response_headers = {str(k).lower(): str(v) for k, v in headers.items()}
        if (status != 200 or digest != ref.get("sha256") or
                digest != response_headers.get("x-content-sha256") or len(content) != ref.get("bytes")):
            raise RuntimeError("Artifact hash/size/response header mismatch: " + name)
        dest = out / "artifacts" / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(content)
        verified.append({"uri": uri, "sha256": digest, "bytes": len(content), "verified": True})
    summary = {"status": "VERIFIED", "job_id": job_id, "trace_id": manifest.get("trace_id"),
               "terminal_status": state["status"], "artifact_count": len(verified),
               "artifacts": verified, "elapsed_seconds": round(time.monotonic() - start, 3)}
    (out / "download-verification.json").write_text(json.dumps(summary, indent=2) + "\n")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", required=True)
    parser.add_argument("--request", required=True, type=Path)
    parser.add_argument("--key", required=True)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--poll-interval", type=float, default=1)
    parser.add_argument("--timeout", type=float, default=1800)
    args = parser.parse_args()
    print(json.dumps(run(args.url, args.request, args.key, args.out,
                         args.poll_interval, args.timeout), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
