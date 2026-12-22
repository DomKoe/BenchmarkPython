"""The committed suite: baseline plus added cases."""
import ast
import re

from conftest import ROOT, expected_results
from generator.build import build, manifest_path
from generator.model import load_manifest
from test_baseline import meaning, original

ADDED = range(1231, 1301)


def test_added_cases_keep_their_code_and_labels():
    built = build(manifest_path('extended'))
    for number in ADDED:
        path = f'testcode/BenchmarkTest{number:05d}.py'
        assert ast.dump(ast.parse(built[path])) == meaning(path, original(path)), path
    old = original('expectedresults-0.1.csv').splitlines()[1:]
    assert built['expectedresults-0.2.csv'].splitlines()[1:len(old) + 1] == old


def test_every_case_is_in_every_artefact():
    built = build(manifest_path('extended'))
    cases = set(re.findall(r'^(BenchmarkTest\d+),', built['expectedresults-0.2.csv'], re.M))
    _, listed = load_manifest(manifest_path('extended'))
    assert cases == {case.name for case in listed}

    def names(pattern, texts):
        return {m for text in texts for m in re.findall(pattern, text)}

    assert names(r'testcode/(BenchmarkTest\d+)\.py', built) == cases
    assert names(r'templates/web/[a-z]+-\d\d/(BenchmarkTest\d+)\.html', built) == cases
    assert names(r'tcName="(BenchmarkTest\d+)"', [built['data/benchmark-crawler-http.xml']]) == cases
    assert names(r'(?m)^  /[a-z]+-\d\d/(BenchmarkTest\d+):', [built['data/openapi.yaml']]) == cases
    indexes = [text for path, text in built.items() if path.endswith('-Index.html')]
    assert names(r">(BenchmarkTest\d+)</a>", indexes) == cases
