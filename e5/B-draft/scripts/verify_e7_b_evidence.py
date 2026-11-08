"""Offline evidence consistency checks; never claims a fresh Docker run."""
import argparse
import csv
import json
from pathlib import Path
from e7_b_oracle import evaluate

CASES = ['unit-tests', 'success', 'wrong-output', 'invalid-candidate', 'build-failed', 'runtime-timeout']


def verify(directory):
    root = Path(directory)
    report = json.loads((root / 'gate-result.json').read_text())
    rows = report['cases']
    if report.get('passed') is not True or [r['case'] for r in rows] != CASES or not all(r['passed'] is True for r in rows):
        raise ValueError('Expected all six successful gate checks')
    with (root / 'results.csv').open(newline='') as stream:
        csv_rows = list(csv.DictReader(stream))
    if len(csv_rows) != 6:
        raise ValueError('CSV case count differs')
    for row, csv_row in zip(rows, csv_rows):
        for key, value in row.items():
            if csv_row.get(key) != str(value):
                raise ValueError('CSV differs from JSON')
    for row in rows[1:]:
        folder = root / row['case']
        result = json.loads((folder / 'stdout.log').read_text())
        evaluate(row['case'], row['exit_code'], result)
        if row['case'] != 'invalid-candidate':
            if json.loads((folder / 'evidence/result.json').read_text()) != result:
                raise ValueError('Saved result differs from CLI output')
        for name in ['command.json', 'stdout.log', 'stderr.log']:
            if not (folder / name).is_file():
                raise ValueError('Missing case command or raw log')
        if row['case'] == 'runtime-timeout':
            injection = json.loads((folder / 'fault-injection.json').read_text())
            if injection['delay_seconds'] != 10 or injection['verify_timeout_seconds'] != 1:
                raise ValueError('Unexpected timeout injection')
            error = (folder / 'evidence/cleanup-check/stderr.log').read_text().lower()
            if 'no such' not in error:
                raise ValueError('No saved container removal evidence')
    return {'passed': True, 'cases': 6, 'scope': 'Saved evidence consistency; not a fresh Docker run'}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--run-dir', required=True)
    args = parser.parse_args()
    try:
        result = verify(args.run_dir)
    except (ValueError, OSError, KeyError, TypeError, IndexError) as exc:
        print(json.dumps({'passed': False, 'error': str(exc)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
