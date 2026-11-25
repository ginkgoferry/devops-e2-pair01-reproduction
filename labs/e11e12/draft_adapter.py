"""Reuse the maintained E6/E7 DRAFT implementation without replacing it."""
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'e5/B-draft/services/draft/draft/autobuild.py'


def build(project, candidate, out, expected_output, timeout):
    spec = importlib.util.spec_from_file_location('existing_course_draft', SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    report = module.auto_build(project, candidate, out, expected_output, timeout=timeout)
    report['adapter'] = {'implementation': str(SOURCE.relative_to(ROOT)),
                         'implementation_sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                         'candidate_path': str(candidate), 'new_model_api_call': False}
    (out / 'result.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n')
    return report
