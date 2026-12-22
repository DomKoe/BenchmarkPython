import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def expected_results(path=ROOT / 'expectedresults-0.2.csv'):
    """Return {test name: (category, vulnerable, cwe)}."""
    with open(path, newline='') as handle:
        return {r[0]: (r[1], r[2] == 'true', int(r[3]))
                for r in csv.reader(handle) if r and not r[0].startswith('#')}
