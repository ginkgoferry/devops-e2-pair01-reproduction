"""Read-only R1-R3 evidence for human E5 selection; no model call or build."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'services/draft'))
from draft.autobuild import instructions


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def review(baseline, candidates, built=(), keyword='make'):
    if len(candidates) != 3:
        raise ValueError('Review exactly three candidates from one prompt type at a time')
    original = instructions(baseline)
    if not original or not re.fullmatch(r'FROM \S+@sha256:[0-9a-f]{64}', original[0]):
        raise ValueError('Use the actual digest-pinned iter-01/Dockerfile')
    rows = []
    for path in candidates:
        raw = Path(path).read_bytes()
        text = raw.decode('utf-8')
        proposed = instructions(text)
        normalized = digest('\n'.join(proposed))
        remaining = iter(proposed)
        preserved = all(any(line == required for line in remaining) for required in original)
        added = [line for line in proposed if line not in original]
        rows.append({'file': str(Path(path).resolve()), 'sha256': hashlib.sha256(raw).hexdigest(),
                     'normalized_sha256': normalized,
                     'same_from': bool(proposed) and proposed[0] == original[0],
                     'project_instructions_preserved': preserved,
                     'r1_previously_built': normalized in built,
                     'r3_keyword': keyword,
                     'r3_added_instruction_matches': [index for index, line in enumerate(proposed, 1) if line in added and keyword.casefold() in line.casefold()],
                     'dependency_hint_build_essential': any('build-essential' in line for line in added)})
    groups = {}
    for row in rows:
        if row['same_from'] and row['project_instructions_preserved'] and not row['r1_previously_built']:
            groups.setdefault(row['normalized_sha256'], []).append(row['file'])
    return {'normalization': 'Teacher instructions(): strip blank/comment lines, fold backslash continuations, collapse whitespace; case and instruction order unchanged.',
            'built_normalized_sha256': list(built), 'candidates': rows,
            'r2_eligible_groups': [{'normalized_sha256': key, 'files': files, 'count': len(files)} for key, files in groups.items()],
            'status': 'HUMAN_REVIEW_REQUIRED', 'selected_candidate': None,
            'note': 'R1 history must include all prior attempts. Record R1-R4 decisions manually; build-essential is a dependency hint, not an exact make keyword match. Text checks do not prove build or behavior.'}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--baseline', required=True)
    ap.add_argument('--candidate', action='append', required=True)
    ap.add_argument('--built-normalized-sha256', action='append', default=[])
    ap.add_argument('--keyword', default='make')
    ap.add_argument('--out', required=True)
    args = ap.parse_args()
    result = review(Path(args.baseline).read_text(), args.candidate, args.built_normalized_sha256, args.keyword)
    result['baseline_file'] = str(Path(args.baseline).resolve())
    result['baseline_sha256'] = hashlib.sha256(Path(args.baseline).read_bytes()).hexdigest()
    # Preserve a previous review rather than silently overwriting it.
    with Path(args.out).open('x') as handle:
        json.dump(result, handle, ensure_ascii=False, indent=2)
        handle.write('\n')
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except (OSError, ValueError) as exc:
        raise SystemExit(str(exc))
