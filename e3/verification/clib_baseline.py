"""Target-scoped, offline replay of member2 inputs and the leader clib extension."""

import errno
import json
from pathlib import Path
import re
import shutil
import tempfile
import time

from verify import REPO, ROOT, sha256, write_json


MANIFEST_OLD = '{"clib.json", "package.json", 0}'
MANIFEST_NEW = '{"custom-manifest.json", 0}'
SNAPSHOT_FILES = ("Makefile", "src/version.h", "src/common/clib-settings.c",
                  "src/clib-configure.c", "src/clib-configure.d",
                  "src/common/clib-settings.d")


def snapshot(recorder, name, tree):
    directory = recorder.output / "snapshots" / name
    for filename in SNAPSHOT_FILES:
        path = tree / filename
        if path.is_file():
            target = directory / filename
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, target)


def replace_once(path, before, after):
    text = path.read_text()
    if text.count(before) != 1:
        raise ValueError(f"Expected exactly one replacement in {path.name}")
    path.write_text(text.replace(before, after, 1))


def edit_after_build(recorder, tree, filename, before, after, label):
    time.sleep(1.1)  # GNU Make 3.81 uses second-resolution timestamps.
    replace_once(tree / filename, before, after)
    recorder.check(f"{label}-newer-than-binary",
                   (tree / filename).stat().st_mtime > (tree / "clib-configure").stat().st_mtime)


def check_configure(recorder, label, tree, probe, new_behavior=False):
    # The upstream code returns -ENOMEM when no recognized manifest can be read.
    # POSIX maps this to 244. Reject 127, signals, timeouts and all other exits.
    expected_exit = (-errno.ENOMEM) % 256 if new_behavior else 0
    entry = recorder.run(label, [str(tree / "clib-configure")], probe,
                         expected_exit=expected_exit)
    combined = entry["stdout"] + entry["stderr"]
    has_success = "configured 0 packages" in combined
    recorder.check(f"{label}-semantic-output", has_success == (not new_behavior))


def clib_baseline(recorder, source, repair_ref=None):
    oracle = json.loads((ROOT / "fixtures" / "clib" / "oracle.json").read_text())
    write_json(recorder.output / "oracle.json", oracle)
    ref = repair_ref or oracle["member_delivery_commit"]
    recorder.check("member-ref-is-full-sha", bool(re.fullmatch(r"[0-9a-f]{40}", ref)))
    recorder.check("local-upstream-clone-exists", source.is_dir())
    recorder.path_labels[str(source)] = "<local-upstream-clone>"
    delivery = {"source_commit": oracle["source_commit"], "member_commit": ref,
                "review_status": "INDEPENDENT_BEHAVIOR_CHECK_ONLY",
                "member_final_acceptance": (
                    oracle["member_delivery_status"]
                    if ref == oracle["member_delivery_commit"]
                    else "PENDING_REVIEW_OF_OVERRIDE_REF"
                ),
                "provenance": "B_GROUP_ORACLE", "files": {}}
    member_dir = recorder.output / "member-inputs"
    member_dir.mkdir()
    for filename in ("fix.patch", "sample/PINNED.json", "md-report.json"):
        entry = recorder.run(f"read-member-{Path(filename).name}",
                             ["git", "show", f"{ref}:e3/repair/{filename}"], REPO)
        destination = member_dir / Path(filename).name
        destination.write_text(entry["stdout"])
        delivery["files"][filename] = {"sha256": sha256(destination)}
    write_json(recorder.output / "member-delivery.json", delivery)
    pin = json.loads((member_dir / "PINNED.json").read_text())
    recorder.check("member-source-version-matches", pin["repository"]["commit"] == oracle["source_commit"])
    member_patch = member_dir / "fix.patch"

    with tempfile.TemporaryDirectory(prefix="e3-clib-leader-") as directory:
        work = Path(directory)
        tree = work / "clib"
        probe = work / "manifest-probe"
        probe.mkdir()
        write_json(probe / "clib.json", {"name": "probe", "version": "1.0.0"})
        recorder.path_labels[str(work)] = "<isolated-clib-workspace>"
        recorder.run("clone-upstream-local", ["git", "clone", "--local", "--no-hardlinks",
                     "--no-checkout", str(source), str(tree)], work)
        recorder.run("checkout-clib-c0", ["git", "checkout", "--detach", oracle["source_commit"]], tree)
        recorder.run("source-sha", ["git", "rev-parse", "HEAD"], tree,
                     expected_stdout=oracle["source_commit"] + "\n")
        for filename, expected in oracle["input_hashes"].items():
            recorder.check(f"original-sha256-{filename}", sha256(tree / filename) == expected)
        upstream = recorder.run("read-upstream-c1-makefile", ["git", "show",
                                f"{oracle['upstream_reference_commit']}:Makefile"], tree)["stdout"]
        (recorder.output / "Makefile.C1-reference").write_text(upstream)
        recorder.run("curl-config-version", ["curl-config", "--version"], tree)
        recorder.run("curl-config-cflags", ["curl-config", "--cflags"], tree)
        recorder.run("curl-config-libs", ["curl-config", "--libs"], tree)
        recorder.run("c0-clean", ["make", "clean"], tree)
        snapshot(recorder, "01-clib-original", tree)
        recorder.run("c0-build", ["make", "clib-configure"], tree, timeout=300)
        recorder.run("c0-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="2.8.5\n")
        check_configure(recorder, "c0-manifest", tree, probe)

        # B-07 independently reproduced on the member's actual .c dependency.
        settings = tree / "src/common/clib-settings.c"
        settings_original = settings.read_bytes()
        edit_after_build(recorder, tree, "src/common/clib-settings.c", MANIFEST_OLD,
                         MANIFEST_NEW, "member-source-edit")
        old_binary_hash = sha256(tree / "clib-configure")
        entry = recorder.run("c0-source-incremental", ["make", "clib-configure"], tree)
        recorder.check("c0-missed-source-rebuild", "-o clib-configure" not in entry["stdout"] and
                       sha256(tree / "clib-configure") == old_binary_hash)
        check_configure(recorder, "c0-stale-manifest", tree, probe)
        snapshot(recorder, "02-clib-source-stale", tree)
        recorder.run("c0-control-clean", ["make", "clean"], tree)
        recorder.run("c0-control-build", ["make", "clib-configure"], tree, timeout=300)
        check_configure(recorder, "c0-control-new-manifest", tree, probe, new_behavior=True)
        write_json(probe / "custom-manifest.json", {"name": "probe", "version": "1.0.0"})
        check_configure(recorder, "c0-control-matching-manifest", tree, probe)
        (probe / "custom-manifest.json").unlink()  # Only the probe generated by this run.
        settings.write_bytes(settings_original)

        # B-08/B-09 member macro repair; do not modify his branch or report.
        recorder.run("member-patch-check", ["git", "apply", "--check", str(member_patch)], tree)
        recorder.run("member-patch-apply", ["git", "apply", str(member_patch)], tree)
        recorder.check("member-patch-equals-upstream-c1", (tree / "Makefile").read_text() == upstream)
        recorder.run("member-clean", ["make", "clean"], tree)
        recorder.run("member-build", ["make", "clib-configure"], tree, timeout=300)
        check_configure(recorder, "member-original-manifest", tree, probe)
        edit_after_build(recorder, tree, "src/common/clib-settings.c", MANIFEST_OLD,
                         MANIFEST_NEW, "member-fixed-source-edit")
        entry = recorder.run("member-source-incremental", ["make", "clib-configure"], tree,
                             timeout=300)
        recorder.check("member-source-relinked", "-o clib-configure" in entry["stdout"])
        check_configure(recorder, "member-fixed-manifest", tree, probe, new_behavior=True)
        write_json(probe / "custom-manifest.json", {"name": "probe", "version": "1.0.0"})
        check_configure(recorder, "member-fixed-matching-manifest", tree, probe)
        (probe / "custom-manifest.json").unlink()
        settings.write_bytes(settings_original)
        recorder.run("header-baseline-clean", ["make", "clean"], tree)
        recorder.run("header-baseline-build", ["make", "clib-configure"], tree, timeout=300)
        recorder.run("member-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="2.8.5\n")

        # The member's macro fix does not cover this header; prove the boundary.
        edit_after_build(recorder, tree, "src/version.h", '"2.8.5"', '"9.9.1"', "header-boundary-edit")
        old_binary_hash = sha256(tree / "clib-configure")
        entry = recorder.run("member-header-incremental", ["make", "clib-configure"], tree)
        recorder.check("member-header-still-missing", "-o clib-configure" not in entry["stdout"] and
                       sha256(tree / "clib-configure") == old_binary_hash)
        recorder.run("member-header-stale-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="2.8.5\n")
        snapshot(recorder, "03-clib-header-stale", tree)
        recorder.run("header-control-clean", ["make", "clean"], tree)
        recorder.run("header-control-build", ["make", "clib-configure"], tree, timeout=300)
        recorder.run("header-control-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="9.9.1\n")

        # Leader extension: compile project objects and include compiler-generated .d.
        implicit = ROOT / "patches" / "clib-implicit.patch"
        recorder.run("clib-implicit-check", ["git", "apply", "--check", str(implicit)], tree)
        recorder.run("clib-implicit-apply", ["git", "apply", str(implicit)], tree)
        recorder.run("clib-implicit-clean", ["make", "clean"], tree)
        recorder.run("clib-implicit-build", ["make", "clib-configure"], tree, timeout=300)
        recorder.run("clib-implicit-initial-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="9.9.1\n")
        dependencies = (tree / "src/clib-configure.d").read_text()
        recorder.check("clib-dot-d-includes-version-header", "src/version.h" in dependencies)
        snapshot(recorder, "04-clib-implicit-built", tree)
        for before, after in (("9.9.1", "9.9.2"), ("9.9.2", "9.9.3")):
            edit_after_build(recorder, tree, "src/version.h", f'"{before}"', f'"{after}"',
                             f"implicit-header-{after}")
            entry = recorder.run(f"clib-implicit-incremental-{after}", ["make", "clib-configure"],
                                 tree, timeout=300)
            recorder.check(f"clib-configure-recompiled-{after}",
                           "src/clib-configure.c -c" in entry["stdout"])
            recorder.run(f"clib-implicit-version-{after}", ["./clib-configure", "--version"], tree,
                         expected_stdout=f"{after}\n")
        check_configure(recorder, "clib-implicit-manifest-regression", tree, probe)
        recorder.run("clib-implicit-default-all", ["make", "all"], tree, timeout=300)
        bins = ("clib", "clib-install", "clib-search", "clib-init", "clib-configure",
                "clib-build", "clib-update", "clib-upgrade", "clib-uninstall")
        for binary in bins:
            recorder.check(f"default-binary-{binary}-exists", (tree / binary).is_file())
        snapshot(recorder, "05-clib-implicit-verified", tree)

        # B-10: apply an invalid candidate, reject it and restore the known-good state.
        makefile = tree / "Makefile"
        known_good = makefile.read_bytes()
        good_hash = sha256(makefile)
        invalid = ROOT / "patches" / "clib-invalid.patch"
        decision = {"candidate": "patches/clib-invalid.patch", "decision": "PENDING",
                    "known_good_makefile_sha256": good_hash, "provenance": "B_GROUP_ORACLE"}
        try:
            recorder.run("clib-invalid-check", ["git", "apply", "--check", str(invalid)], tree)
            recorder.run("clib-invalid-apply", ["git", "apply", str(invalid)], tree)
            snapshot(recorder, "06-clib-invalid", tree)
            recorder.run("clib-invalid-build", ["make", "-B", "clib-configure"], tree,
                         expected_exit=2, timeout=300)
            failure = recorder.commands[-1]
            recorder.check("clib-invalid-failure-cause", "E3_LEADER_INVALID_CANDIDATE" in failure["stderr"])
            decision.update(decision="REJECT", observed_exit_code=failure["exit_code"],
                            reason="Candidate deliberately aborts the link recipe; build exits 2")
        finally:
            makefile.write_bytes(known_good)
            decision["restored_makefile_sha256"] = sha256(makefile)
            write_json(recorder.output / "clib-candidate-decision.json", decision)
        recorder.check("clib-known-good-makefile-restored", sha256(makefile) == good_hash)
        recorder.run("clib-restored-clean", ["make", "clean"], tree)
        recorder.run("clib-restored-build", ["make", "all"], tree, timeout=300)
        recorder.run("clib-restored-version", ["./clib-configure", "--version"], tree,
                     expected_stdout="9.9.3\n")
        check_configure(recorder, "clib-restored-manifest", tree, probe)
        snapshot(recorder, "07-clib-restored", tree)
        decision["restored_build_and_test"] = "PASSED"
        write_json(recorder.output / "clib-candidate-decision.json", decision)
        delivery["independent_macro_behavior"] = "PASSED"
        delivery["leader_implicit_and_recovery"] = "PASSED"
        write_json(recorder.output / "member-delivery.json", delivery)
