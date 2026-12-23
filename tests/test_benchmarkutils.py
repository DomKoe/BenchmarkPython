"""The categories patch for BenchmarkUtils, the scorer this suite does not ship."""
import os
import re
import subprocess

import pytest

from conftest import ROOT
from generator.build import load_categories

PATCH = ROOT / 'docs' / 'benchmarkutils' / 'categories.patch'


def test_the_patch_adds_the_new_categories_with_their_cwes():
    added = ''.join(line[1:] for line in PATCH.read_text().splitlines(keepends=True)
                    if line.startswith('+') and not line.startswith('+++'))
    found = dict(re.findall(r'<id>(\w+)</id>.*?<cwe>(\d+)</cwe>', added, re.S))
    categories = load_categories()
    assert found == {name: str(categories[name]['cwe']) for name in ('ssrf', 'ssti', 'nosqli', 'loginjection', 'csvi', 'zipslip')}


def test_the_patch_applies_to_a_fresh_clone(tmp_path):
    source = os.environ.get('BENCHMARKUTILS_DIR')
    if not source:
        pytest.skip('set BENCHMARKUTILS_DIR to a clone of BenchmarkUtils')
    clone = tmp_path / 'BenchmarkUtils'
    subprocess.run(['git', 'clone', '-q', source, str(clone)], check=True)
    subprocess.run(['git', '-C', str(clone), 'apply', '--check', str(PATCH)], check=True)
