import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


from generator.build import manifest_path, results_name   # noqa: E402
from generator.model import load_manifest                 # noqa: E402

RESULTS = results_name(load_manifest(manifest_path('extended'))[0])


def expected_results(path=ROOT / RESULTS):
    """Return {test name: (category, vulnerable, cwe)}."""
    with open(path, newline='') as handle:
        return {r[0]: (r[1], r[2] == 'true', int(r[3]))
                for r in csv.reader(handle) if r and not r[0].startswith('#')}
