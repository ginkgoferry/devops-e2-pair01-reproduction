"""E7 leader boundary: repeated output must not satisfy single greeting."""
from pathlib import Path
from unittest.mock import patch
from draft.autobuild import verify_built_image
import pytest


def test_duplicate_greeting_is_rejected_and_raw_stdout_retained(tmp_path):
    def execute(command, stdout, stderr, timeout):
        Path(stdout).write_text('hello E3\nhello E3\n')
        Path(stderr).write_text('')
        return 0
    report = {}
    with patch('draft.autobuild.execute', side_effect=execute):
        with pytest.raises(ValueError, match='Program verification failed'):
            verify_built_image('sha256:' + 'a' * 64, tmp_path, report, 'hello E3', 10)
    assert report['verification']['exit_code'] == 0
    assert report['verification']['output_matches'] is False
    assert report['verification']['actual_output'] == 'hello E3\nhello E3\n'
