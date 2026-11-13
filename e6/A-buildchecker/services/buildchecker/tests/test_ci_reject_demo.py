"""Teaching oracle for the E7 protected-branch demonstration."""
import pytest

from buildchecker.cli import main


def test_version_returns_success():
    with pytest.raises(SystemExit) as result:
        main(["--version"])
    assert result.value.code == 0
