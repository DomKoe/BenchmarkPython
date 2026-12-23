import csv
import os
import sys
from pathlib import Path

import pytest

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


# Set to 1 only where running deliberately vulnerable code is acceptable: in the
# container of verify/test.sh, or on a machine that is thrown away afterwards.
OPT_IN = 'BENCHMARK_RUN_VULNERABLE'


def runs_a_shipped_sink(case, library):
    """Is this the real sink, and not a stand-in a test put in its place?"""
    from generator.model import load_components
    shipped = load_components()
    return (case.sink in shipped.names('sinks')
            and library.get('sinks', case.sink).meta == shipped.get('sinks', case.sink).meta)


@pytest.fixture(autouse=True)
def vulnerable_handlers_stay_off_this_machine(monkeypatch):
    if os.environ.get(OPT_IN) == '1':
        return
    from verify import probe
    build = probe.handler_app

    def guarded(case, library, **names):
        if runs_a_shipped_sink(case, library):
            pytest.skip(f'runs a vulnerable handler; use verify/test.sh or set {OPT_IN}=1')
        return build(case, library, **names)

    monkeypatch.setattr(probe, 'handler_app', guarded)
