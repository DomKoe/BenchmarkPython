"""verify/score.py: the counting and the choice of disagreements to review."""
import json

import pytest

from verify import score


def test_counts_splits_by_label_and_report():
    expected = {name: ('sqli', real, 89) for name, real in
                (('a', True), ('b', True), ('c', False), ('d', False))}
    flagged = {'a': True, 'b': False, 'c': True, 'd': False}
    assert score.counts(expected, expected, flagged) == (1, 1, 1, 1)


def test_sample_is_stable_balanced_and_leaves_out_case_657():
    rows = [('Bandit', 'main', category, f'BenchmarkTest{n:05d}', direction, '')
            for n, category, direction in
            ((n, ('sqli', 'xss', 'cmdi')[n % 3],
              ('false positive', 'false negative')[n % 2]) for n in range(600, 700))]
    chosen = score.sample(rows)
    assert chosen == score.sample(list(reversed(rows)))
    assert len(chosen) == score.PER_TOOL
    assert not any(row[3] == 'BenchmarkTest00657' for row in chosen)
    assert sum(row[4] == 'false positive' for row in chosen) == score.PER_TOOL // 2
    assert {row[2] for row in chosen} == {'sqli', 'xss', 'cmdi'}


def bandit_reports(raw, json_results, sarif_results, errors=(), scanned=('1', '2')):
    path = './BenchmarkTest0000{}.py'
    (raw / 'bandit.json').write_text(json.dumps({
        'errors': list(errors),
        'metrics': {path.format(n): {} for n in scanned},
        'results': [{'filename': path.format(n), 'test_id': rule} for n, rule in json_results]}))
    results = [{'ruleId': rule, 'locations': [{'physicalLocation': {
        'artifactLocation': {'uri': path.format(n)}}}]} for n, rule in sarif_results]
    (raw / 'bandit.sarif').write_text(json.dumps({'runs': [{
        'tool': {'driver': {'version': '1', 'rules': [
            {'id': 'B1', 'properties': {'tags': ['external/cwe/cwe-89']}}]}},
        'results': results}]}))


FILES = {'BenchmarkTest00001', 'BenchmarkTest00002'}


def test_bandit_findings_reads_reports_that_agree(tmp_path):
    bandit_reports(tmp_path, [('1', 'B1')], [('1', 'B1')])
    assert score.bandit_findings(tmp_path, FILES)[2] == {'BenchmarkTest00001': {('B1', 89)}}


@pytest.mark.parametrize('in_json, in_sarif', [
    ([('1', 'B1')], []),                                # finding missing from SARIF
    ([], [('1', 'B1')]),                                # finding missing from JSON
    ([('1', 'B1')], [('2', 'B1')]),                     # another case
    ([('1', 'B1'), ('1', 'B1')], [('1', 'B1')]),        # another count
])
def test_bandit_findings_stops_when_the_two_reports_differ(tmp_path, in_json, in_sarif):
    bandit_reports(tmp_path, in_json, in_sarif)
    with pytest.raises(SystemExit, match='differ'):
        score.bandit_findings(tmp_path, FILES)


@pytest.mark.parametrize('fault', [{'errors': ['bad']}, {'scanned': ('1',)}])
def test_bandit_findings_stops_on_a_scan_error_or_unscanned_file(tmp_path, fault):
    bandit_reports(tmp_path, [], [], **fault)
    with pytest.raises(SystemExit):
        score.bandit_findings(tmp_path, FILES)


@pytest.mark.parametrize('errors, scanned', [(['bad'], ['1', '2']), ([], ['1'])])
def test_semgrep_findings_stops_on_a_scan_error_or_unscanned_file(tmp_path, errors, scanned):
    (tmp_path / 'semgrep.json').write_text(json.dumps({
        'errors': errors, 'results': [], 'version': '1',
        'paths': {'scanned': [f'BenchmarkTest0000{n}.py' for n in scanned]}}))
    with pytest.raises(SystemExit):
        score.semgrep_findings(tmp_path, FILES)


def test_semgrep_is_summarised_only_if_it_ran(tmp_path):
    (tmp_path / 'raw').mkdir()
    assert [tool for tool, _ in score.tools_run(tmp_path)] == ['Bandit']
    (tmp_path / 'raw' / 'semgrep.json').write_text('{}')
    assert [tool for tool, _ in score.tools_run(tmp_path)] == ['Bandit', 'Semgrep']


EXPECTED = {f'c{n}': ('sqli', n < 3, 89) for n in range(1, 5)}       # c1, c2 vulnerable
COMPONENTS = {'c1': ('form', 'assign', 's1'), 'c2': ('form', 'relay', 's1'),
              'c3': ('args', 'assign', 's1'), 'c4': ('args', 'assign', 's2')}
FLAGGED = {'c1': True, 'c2': False, 'c3': True, 'c4': False}


def test_rates_are_grouped_by_each_component():
    assert score.by_component(EXPECTED, FLAGGED, COMPONENTS, 'sources') == [
        ('args', 0, 0, 1, 1), ('form', 1, 1, 0, 0)]
    assert score.by_component(EXPECTED, FLAGGED, COMPONENTS, 'flows') == [
        ('assign', 1, 0, 1, 1), ('relay', 0, 1, 0, 0)]
    assert score.by_component(EXPECTED, FLAGGED, COMPONENTS, 'sinks') == [
        ('s1', 1, 1, 1, 0), ('s2', 0, 0, 0, 1)]


def test_the_breakdown_gives_no_rate_where_there_is_no_case():
    text = score.breakdown({'Bandit': FLAGGED}, EXPECTED, COMPONENTS)
    assert '| `relay` | 0.0% (0/1) | n/a |' in text
    assert '## Bandit, by flow' in text and '4 cases' in text


def test_a_case_without_metadata_stops_the_run():
    with pytest.raises(SystemExit, match='c4'):
        score.breakdown({'Bandit': FLAGGED}, EXPECTED,
                        {k: v for k, v in COMPONENTS.items() if k != 'c4'})
