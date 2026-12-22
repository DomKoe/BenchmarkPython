"""The committed suite: baseline plus added cases."""
import ast
import re

from conftest import RESULTS, ROOT, expected_results
from generator.build import build, manifest_path
from generator.model import label, load_components, load_manifest
from test_baseline import meaning, original

ADDED = range(1231, 1301)
# Every label that differs from the pattern rule. Reasons: docs/label-changes.md
CHANGED = {1291, 1293, 1295, 1299}


def rows(text):
    return [line.split(',') for line in text.splitlines() if not line.startswith('#')]


def test_added_cases_keep_their_code_and_labels():
    built = build(manifest_path('extended'))
    for number in ADDED:
        path = f'testcode/BenchmarkTest{number:05d}.py'
        assert ast.dump(ast.parse(built[path])) == meaning(path, original(path)), path
    old = rows(original('expectedresults-0.1.csv'))
    new = rows(built[RESULTS])[:len(old)]
    assert [row[:2] + row[3:] for row in new] == [row[:2] + row[3:] for row in old]
    assert {int(a[0][-5:]) for a, b in zip(new, old) if a != b} == {
        number for number in CHANGED if number <= len(old)}


def test_changed_labels_are_exactly_the_recorded_ones():
    library = load_components()
    release, cases = load_manifest(manifest_path('extended'))
    assert release['labelling'] == 'exploitability'
    pattern = {case.name: label(case, library) for case in cases}
    committed = expected_results()
    changed = {case.number for case in cases if committed[case.name][1] != pattern[case.name]}
    assert changed == CHANGED


def test_the_documented_label_changes_are_exactly_the_recorded_ones():
    text = (ROOT / 'docs' / 'label-changes.md').read_text(encoding='utf-8')
    sections = re.findall(r'(?ms)^## Changed in .*?(?=^## |\Z)', text)
    listed = [int(n) for section in sections
              for n in re.findall(r'(?m)^\| (\d{5}) \|', section)]
    assert sorted(listed) == sorted(CHANGED)


def test_the_baseline_keeps_the_pattern_rule():
    release, _ = load_manifest(manifest_path('baseline'))
    assert 'labelling' not in release


def test_every_case_is_in_every_artefact():
    built = build(manifest_path('extended'))
    cases = set(re.findall(r'^(BenchmarkTest\d+),', built[RESULTS], re.M))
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
