"""Compare A's returned bytes with B's original live job; emit technical receipt."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_text())


def verify(shared, received, out):
    a = load(received / 'e12-live-20261201/A侧技术确认_待B签收.json')
    assert a['a_confirmed'] is True
    client = received / 'e12-live-20261201/a-live-01'
    job = shared / 'work/api-jobs' / a['job_id']
    evidence = job / 'evidence'
    result = load(evidence / 'result.json')
    assert result == load(client / 'result.json')
    assert result['status'] == load(job / 'state.json')['status'] == 'SUCCEEDED'
    assert result['trace_id'] == a['trace_id']
    assert result['target_commit'] == a['target_commit']
    assert result['execution_image_id'] == a['execution_image_id']
    source = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=shared, text=True).strip()
    assert source == a['source_commit']
    assert digest(evidence / 'incremental-check.json') == a['incremental_report_sha256']
    for item in result['artifacts']:
        assert item['uri'].startswith('artifact://' + a['job_id'] + '/')
        file = evidence / item['uri'].split('/', 3)[3]
        assert file.resolve().is_relative_to(evidence.resolve())
        assert file.stat().st_size == item['bytes'] and digest(file) == item['sha256']
    downloads = [p for p in (client / 'download').rglob('*') if p.is_file()]
    for file in downloads:
        assert file.read_bytes() == (evidence / file.relative_to(client / 'download')).read_bytes()
    stages = ['draft', 'full-check', 'incremental-check', 'repair', 'recheck']
    assert [s['name'] for s in result['stages']] == stages
    for name in stages:
        stage = load(evidence / (name + '.json'))
        assert (stage['job_id'], stage['trace_id'], stage['status']) == (a['job_id'], a['trace_id'], 'SUCCEEDED')
        commit = result['base_commit'] if name == 'full-check' else result['target_commit']
        assert stage['commit'] == commit
    repair = load(evidence / 'repair.json')['data']
    assert repair['input_report']['sha256'] == a['incremental_report_sha256']
    incremental = load(evidence / 'incremental-a/all-target-report.json')
    reference = load(evidence / 'target-a-reference/all-target-report.json')
    for key in ['actual', 'declared']:
        assert {t: sorted(set(ds)) for t, ds in incremental[key].items()} == {
            t: sorted(set(ds)) for t, ds in reference[key].items()}
    normalized = lambda x: sorted((f['type'], f['target'], f['dependency']) for f in x['findings'])
    assert normalized(incremental) == normalized(reference)
    before = load(evidence / 'incremental-report.json')
    final = load(evidence / 'recheck.json')['data']
    assert all(final['validation']['checks'].values()) and final['validation']['accepted']
    assert sum(f['type'] == 'MISSING' for f in before['findings']) == 30
    assert not any(f['type'] == 'MISSING' for f in final['findings'])
    redundant = lambda x: sorted((f['target'], f['dependency']) for f in x['findings'] if f['type'] == 'REDUNDANT')
    assert redundant(before) == redundant(final) and len(redundant(final)) == 8
    other_missing = sum(f['type'] == 'MISSING' and f['target'] != 'clib-configure'
                        for f in load(evidence / 'final-full/full/findings.json')['findings'])
    assert other_missing == 138
    executions = load(evidence / 'runtime/executions.json')['executions']
    for execution in executions:
        folder = evidence / 'runtime' / Path(execution['evidence']).name
        inspect = load(folder / 'container.json')
        assert execution['actual_image_id'] == inspect['Image'] == a['execution_image_id']
        assert execution['network_mode'] == inspect['NetworkMode'] == 'none'
        assert execution['removed'] and execution['exit_code'] == 0 and inspect['ReadonlyRootfs']
    project = shared / 'data/clib-integration/repo'
    tracked = subprocess.check_output(['git', 'ls-tree', '-r', 'HEAD'], cwd=project, text=True).splitlines()
    for entry in tracked:
        meta, name = entry.split('\t')
        assert (project / name).read_bytes() == subprocess.check_output(['git', 'cat-file', 'blob', meta.split()[2]], cwd=project)
    receipt = dict(status='PASS', source_commit=source, job_id=a['job_id'], trace_id=a['trace_id'],
                   target_commit=a['target_commit'], execution_image_id=a['execution_image_id'],
                   incremental_report_sha256=a['incremental_report_sha256'],
                   artifacts_verified=len(result['artifacts']), a_downloaded_files_compared=len(downloads),
                   all_targets_equal=True, observed_targets=len(incremental['actual']),
                   runtime_operations=len(executions), original_tracked_files_unchanged=len(tracked),
                   target_missing_before=30, target_missing_after=0, target_redundant_after=8,
                   other_target_missing=other_missing,
                   executor='Codex, authorized technical verification for B leader 241051006',
                   verified_at=datetime.now(timezone.utc).isoformat())
    out.mkdir(parents=True, exist_ok=True)
    (out / 'b-live-verification.json').write_text(json.dumps(receipt, ensure_ascii=False, indent=2) + '\n')
    joint = dict(a)
    joint.update(status='A_B_TECHNICAL_CONFIRMED', b_confirmed=True, joint_signoff=True,
                 signoff_type='technical verification; no teacher acceptance or handwritten signature asserted',
                 b_confirmation_scope='Server originals, returned bytes, complete graphs, same-image execution and target repair',
                 b_executor=receipt['executor'], b_confirmed_at=receipt['verified_at'],
                 b_evidence='b-live-verification.json',
                 a_original_confirmation_sha256=digest(received / 'e12-live-20261201/A侧技术确认_待B签收.json'))
    (out / 'joint-technical-signoff.json').write_text(json.dumps(joint, ensure_ascii=False, indent=2) + '\n')
    print(json.dumps(receipt, ensure_ascii=False))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['shared', 'received', 'out']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args()
    verify(args.shared, args.received, args.out)
