"""Verify the E11-B mixed input and repair against two missing headers."""
import json
import tempfile
import unittest
from pathlib import Path

from prepare_member1 import prepare
from lab import patch, run, validate


class Member1E11Mixed(unittest.TestCase):
    def test_fixed_target_report_repairs_both_headers(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            candidate = root / 'candidate.Dockerfile'
            candidate.write_text('FROM python:3.13-slim\n', encoding='utf-8')
            inputs = root / 'inputs'
            prepare(inputs, 'mixed', candidate)
            project = inputs / 'project'
            request = json.loads((inputs / 'request.json').read_text())
            envelope = json.loads((inputs / 'fixed-md.json').read_text())
            target = run(['git', 'rev-parse', 'HEAD'], project).strip()
            self.assertEqual(envelope['commit'], target)
            self.assertEqual(request['target'], target)
            before = (project / 'Makefile').read_bytes()
            diff, plan = patch(project, envelope['data'])
            self.assertEqual(
                {(edit['target'], edit['dependency'], edit['style']) for edit in plan},
                {('main.o', 'config.h', 'mixed'), ('main.o', 'extra.h', 'mixed')},
            )
            self.assertEqual((project / 'Makefile').read_bytes(), before)
            patchfile = root / 'candidate.patch'
            patchfile.write_text(diff, encoding='utf-8')
            result = validate(project, patchfile, root / 'validation')
            self.assertTrue(result['accepted'], result)
            self.assertEqual(
                (project / 'Makefile').read_bytes(),
                before.replace(
                    b'main.o: main.c $(HEADERS)',
                    b'main.o: main.c $(HEADERS) config.h extra.h',
                ),
            )
