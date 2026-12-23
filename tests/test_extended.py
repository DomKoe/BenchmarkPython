"""The committed suite: baseline plus added cases."""
import ast
import re

import pytest

from conftest import RESULTS, ROOT, expected_results
from generator.build import build, manifest_path
from generator.model import label, load_components, load_manifest
from test_baseline import meaning, original

ADDED = range(1231, 1301)
# Every label that differs from the pattern rule. Reasons: docs/label-changes.md
CHANGED = {1291, 1293, 1295, 1299,
           67, 68, 450, 451, 453, 495, 496, 515, 531, 532, 533,
           596, 654, 655, 1178, 1271, 1273, 1277, 1279}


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


NEW_SOURCES = ('upload_param', 'json_body_param', 'session_param', 'wsgi_environ_param')


@pytest.mark.parametrize('source', NEW_SOURCES)
def test_new_sources_have_their_coverage(source):
    _, cases = load_manifest(manifest_path('extended'))
    results = expected_results()
    for vulnerable in (True, False):
        found = [case for case in cases
                 if case.source == source and results[case.name][1] is vulnerable]
        assert len({case.flow for case in found}) >= 4, vulnerable
        assert len({results[case.name][0] for case in found}) >= 8, vulnerable


def test_session_fed_trust_cases_are_not_safe():
    """These handlers put the client header into the session before the sink runs."""
    library = load_components()
    _, cases = load_manifest(manifest_path('extended'))
    results = expected_results()
    stores = {'session_value_input', 'session_tainted_input_safe_constant',
              'session_flag_input'}
    assert [case.number for case in cases
            if results[case.name][0] == 'trustbound' and not results[case.name][1]
            and library.get('sources', case.source).meta.get('handler') in stores] == []


def test_session_param_is_not_paired_with_trustbound():
    """Its header is already in the session the probe searches, whatever the flow does."""
    _, cases = load_manifest(manifest_path('extended'))
    results = expected_results()
    assert [case.number for case in cases
            if case.source == 'session_param' and results[case.name][0] == 'trustbound'] == []
