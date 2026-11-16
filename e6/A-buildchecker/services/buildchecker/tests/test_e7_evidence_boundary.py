"""A rejected non-target access must never become positive evidence."""
from buildchecker.fullcheck import analyze


def test_failed_open_does_not_hide_redundant_declared_header(tmp_path):
    trace = tmp_path / "trace"
    trace.mkdir()
    (trace / "t.10").write_text(
        'execve("/usr/bin/make", ["make", "app"], []) = 0\n'
        'clone(child_stack=NULL, flags=SIGCHLD) = 11\n', encoding="utf-8")
    (trace / "t.11").write_text(
        'openat(AT_FDCWD, "main.c", O_RDONLY) = 3\n'
        'openat(AT_FDCWD, "unused.h", O_RDONLY) = -1 ENOENT (No such file)\n'
        'openat(AT_FDCWD, "main.o", O_WRONLY|O_CREAT, 0666) = 4\n', encoding="utf-8")
    db = tmp_path / "make-db.txt"
    db.write_text("# Files\nmain.o: main.c unused.h\n# files hash-table stats:\n", encoding="utf-8")
    report = analyze(trace, db, "/course/project")
    assert [(f["type"], f["target"], f["dependency"]) for f in report["findings"]] == [
        ("REDUNDANT", "main.o", "unused.h")]
