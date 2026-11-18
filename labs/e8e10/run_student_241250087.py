"""A-track E8/E9 manual-route evidence, with independent assertions."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import time

from lab import buildchecker, commit, fixture, run, save, scan

EXPECTED = {("MISSING", "main.o", "config.h"), ("REDUNDANT", "main.o", "unused.h")}


def triples(report):
    return {(f["type"], f["target"], f["dependency"]) for f in report["findings"]}


def logged(out, name, command, project):
    start = time.monotonic()
    p = subprocess.run(command, cwd=project, capture_output=True, text=True, timeout=120)
    (out / (name + ".log")).write_text(p.stdout)
    (out / (name + "-stderr.log")).write_text(p.stderr)
    save(out / (name + "-command.json"), {
        "command": command, "cwd": str(project), "exit_code": p.returncode,
        "elapsed_s": time.monotonic() - start})
    if p.returncode:
        raise ValueError(f"{name} failed; see saved logs")
    return p.stdout


def snapshot(out, label, project):
    folder = out / "inputs" / label
    folder.mkdir(parents=True)
    names = run(["git", "ls-files", "-z"], project).split("\0")
    for name in filter(None, names):
        target = folder / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((project / name).read_bytes())
    save(folder / "hashes.json", {
        n: hashlib.sha256((project / n).read_bytes()).hexdigest() for n in filter(None, names)})


def real_baseline(out, project):
    baseline = scan(project)
    assert triples(baseline) == EXPECTED
    save(out / "gcc-projection.json", baseline)
    buildchecker(project, out / "buildchecker")
    edges = json.loads((out / "buildchecker/actual-graph.json").read_text())
    projection = {t: sorted({e["dependency"] for e in edges if e["target"] == t})
                  for t in ("main.o", "helper.o")}
    assert projection == {"main.o": ["config.h", "main.c"], "helper.o": ["helper.c"]}
    baseline["actual"] = projection
    baseline["baseline_source"] = "BuildChecker actual-graph.json projected to object targets"
    save(out / "baseline.json", baseline)
    return baseline


def extension(out):
    out.mkdir()
    project = out / "project"
    fixture(project)
    folder = project / "include"
    folder.mkdir()
    (folder / "bridge.h").write_text("/* no nested include yet */\n")
    (folder / "leaf.h").write_text("#define LEAF 0\n")
    f = project / "config.h"
    f.write_text('#include "include/bridge.h"\n' + f.read_text())
    commit(project, "extension initial nested inputs")
    old = scan(project)
    save(out / "before.json", old)
    buildchecker(project, out / "before-buildchecker")
    (folder / "bridge.h").write_text('#include "leaf.h"\n')
    commit(project, "extension existing nested header adds include")
    updated = scan(project, old)
    save(out / "after.json", updated)
    full = scan(project)
    save(out / "gcc-full.json", full)
    buildchecker(project, out / "after-buildchecker")
    actual = json.loads((out / "after-buildchecker/actual-graph.json").read_text())
    projected = {t: sorted({e["dependency"] for e in actual if e["target"] == t})
                 for t in ("main.o", "helper.o")}
    expected = ["config.h", "include/bridge.h", "include/leaf.h", "main.c"]
    assert updated["actual"]["main.o"] == expected
    assert updated["actual"] == full["actual"] == projected
    assert updated["refreshed"] == ["main.o", "helper.o"] and not updated["reused"]
    assert updated["added"] == [["MISSING", "main.o", "include/leaf.h"]]
    logged(out, "project-history", ["git", "log", "--reverse", "--format=%H %P %s"], project)
    logged(out, "history-bundle", ["git", "bundle", "create", str((out / "history.bundle").resolve()), "HEAD"], project)
    save(out / "verification.json", {"passed": True, "expected_main_dependencies": expected,
                                    "buildchecker_projection_equal": True})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["e8", "e9"])
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=True)
    project = out / "project"
    fixture(project)
    baseline = real_baseline(out, project)
    snapshot(out, "C0", project)
    if args.stage == "e8":
        current = scan(project, baseline)
        save(out / "incremental.json", current)
        assert current["actual"] == baseline["actual"] and current["findings"] == baseline["findings"]
        assert current["reused"] == ["main.o", "helper.o"] and current["refreshed"] == []
        logged(out, "C0-build", ["make", "app"], project)
        assert logged(out, "program-output", ["./app"], project).strip() == "1"
        extension(out / "indirect-extension")
    else:
        logged(out, "C0-build", ["make", "app"], project)
        assert logged(out, "C0-program", ["./app"], project).strip() == "1"
        time.sleep(1.05)
        path = project / "main.c"
        path.write_text(path.read_text().replace("VALUE+helper()", "VALUE+helper()+0"))
        commit(project, "C1 body change")
        logged(out, "C1-build", ["make", "app"], project)
        one = scan(project, baseline)
        save(out / "C1.json", one)
        assert one["reused"] == ["main.o", "helper.o"] and one["refreshed"] == []
        assert triples(one) == EXPECTED and not one["added"] and not one["resolved"]
        snapshot(out, "C1", project)
        time.sleep(1.05)
        path.write_text('#include "extra.h"\n' + path.read_text())
        commit(project, "C2 include change")
        logged(out, "C2-build", ["make", "app"], project)
        two = scan(project, one)
        save(out / "C2.json", two)
        assert two["refreshed"] == ["main.o", "helper.o"] and not two["reused"]
        assert triples(two) == EXPECTED | {("MISSING", "main.o", "extra.h")}
        assert two["added"] == [["MISSING", "main.o", "extra.h"]] and not two["resolved"]
        snapshot(out, "C2", project)
        path = project / "Makefile"
        path.write_text(path.read_text().replace("main.c unused.h", "main.c unused.h config.h extra.h"))
        commit(project, "C3 repair declarations")
        three = scan(project, two)
        save(out / "C3.json", three)
        assert three["reused"] == ["main.o", "helper.o"] and not three["refreshed"]
        assert triples(three) == {("REDUNDANT", "main.o", "unused.h")}
        assert three["resolved"] == [["MISSING", "main.o", "config.h"], ["MISSING", "main.o", "extra.h"]]
        assert not three["added"]
        snapshot(out, "C3", project)
        logged(out, "C3-build", ["make", "app"], project)
        assert logged(out, "C3-program", ["./app"], project).strip() == "1"
        commits = [baseline["commit"], one["commit"], two["commit"], three["commit"]]
        assert len(set(commits)) == 4
        assert run(["git", "rev-list", "--reverse", "HEAD"], project).splitlines() == commits
    assert not run(["git", "status", "--porcelain"], project).strip()
    logged(out, "project-history", ["git", "log", "--reverse", "--format=%H %P %s"], project)
    logged(out, "history-bundle", ["git", "bundle", "create", str((out / "history.bundle").resolve()), "HEAD"], project)
    (out / "结论.txt").write_text("E8: real BuildChecker baseline, exact MD/RD, unchanged reuse verified.\n"
                                if args.stage == "e8" else
                                "E9: C1 reuse; C2 include adds MD extra.h; C3 declarations resolve two MD, retain RD.\n")
    save(out / "verification.json", {"stage": args.stage, "passed": True,
                                    "sample_head": run(["git", "rev-parse", "HEAD"], project).strip(),
                                    "sample_clean": True, "scope": "E8/E9 only, not E10 benchmark"})
    print("VERIFIED", args.stage, str(out))


if __name__ == "__main__":
    main()
