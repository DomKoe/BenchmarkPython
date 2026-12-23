"""The baseline manifest must reproduce the tagged source it was extracted from."""
import ast
import csv
import subprocess
from html.parser import HTMLParser
from xml.dom import minidom

import pytest
import yaml

from conftest import ROOT
from generator.build import build, manifest_path

TAG = 'baseline-source'


def original(path):
    return subprocess.run(['git', '-C', str(ROOT), 'show', f'{TAG}:{path}'],
                          check=True, capture_output=True).stdout.decode().replace('\r\n', '\n')


class Tokens(HTMLParser):
    def __init__(self, text):
        super().__init__(convert_charrefs=True)
        self.tokens = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        self.tokens.append((tag, tuple(attrs)))

    def handle_endtag(self, tag):
        self.tokens.append(('/' + tag,))

    def handle_data(self, data):
        if data.strip():
            self.tokens.append(' '.join(data.split()))


def meaning(path, text):
    """What a file says, ignoring layout."""
    if path.endswith('.py'):
        return ast.dump(ast.parse(text))
    if path.endswith('.html'):
        return Tokens(text).tokens
    if path.endswith('.xml'):
        return [[(n.tagName, sorted(n.attributes.items()))
                 for n in [test, *test.getElementsByTagName('*')]]
                for test in minidom.parseString(text).getElementsByTagName('benchmarkTest')]
    if path.endswith('.yaml'):
        return yaml.safe_load(text)
    return [row for row in csv.reader(text.splitlines())
            if row[0].startswith('#') or int(row[0][-5:]) <= 1230]


@pytest.fixture(scope='module')
def built():
    return build(manifest_path('baseline'))


def test_baseline_reproduces_every_artefact(built):
    # The metadata is an addition: the tagged source has no such file.
    differing = [path for path, content in built.items()
                 if not path.startswith('data/case-metadata')
                 and meaning(path, content) != meaning(path, original(path))]
    assert differing == []


def test_baseline_covers_every_original_file(built):
    listed = subprocess.run(
        ['git', '-C', str(ROOT), 'ls-tree', '-r', '--name-only', TAG,
         'testcode', 'templates/web'], check=True, capture_output=True, text=True).stdout.split()
    listed = [p for p in listed if 'BenchmarkTest' in p and int(p.split('BenchmarkTest')[1][:5]) <= 1230]
    assert set(listed) - set(built) == set()
