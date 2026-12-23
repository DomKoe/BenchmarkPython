"""Each suite says which source, flow and sink built each of its cases."""
import csv

import pytest

from conftest import ROOT
from generator.build import layout, manifest_path
from generator.generate import SUITES, main
from generator.model import load_manifest

NAMES = {'extended': 'data/case-metadata.csv', 'experimental': 'data/case-metadata-experimental.csv',
         'fastapi': 'data/case-metadata-fastapi.csv'}


@pytest.mark.parametrize('suite', SUITES)
def test_every_case_is_listed_with_its_components(suite):
    release, cases = load_manifest(manifest_path(suite))
    assert layout(release)['metadata'] == NAMES[suite]
    with open(ROOT / NAMES[suite], newline='') as handle:
        rows = list(csv.reader(handle))
    assert rows[0] == ['case', 'source', 'flow', 'sink']
    assert rows[1:] == [[c.name, c.source, c.flow, c.sink]
                        for c in sorted(cases, key=lambda c: c.number)]


def test_check_notices_a_changed_metadata_file():
    path = ROOT / NAMES['fastapi']
    before = path.read_bytes()
    path.write_bytes(before + b'x\n')
    try:
        assert main(['--check']) == 1
    finally:
        path.write_bytes(before)
