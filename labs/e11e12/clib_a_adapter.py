"""Run the delivered A detector inside the DRAFT image; keep original provenance."""
import os
from pathlib import Path
from a_vendor.a_clib import collect, projected
from pipeline import Failure, save


def detect(project, out, image_id, old=None):
    os.environ['A_EXECUTION_IMAGE_ID'] = image_id
    report = collect(Path(project), Path(out), old)
    return {'all_targets': report, 'projected': projected(report)}


def compare(current, reference):
    norm = lambda r: sorted((f['type'], f['target'], f['dependency']) for f in r['findings'])
    passed = (current['actual'] == reference['actual'] and
              current['declared'] == reference['declared'] and norm(current) == norm(reference))
    if not passed:
        raise Failure('FINDINGS_MISMATCH', 'A incremental/full graphs or findings differ')
    return {'passed': True, 'all_targets_equal': True}
