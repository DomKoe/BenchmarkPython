"""The scorer for the dynamic scan of verify/dast.sh."""
import json

from verify import dast


def report(tmp_path, category, kind, case):
    entry = {'path': f'/benchmark/{category}-00/{case}'}
    (tmp_path / f'{category}.json').write_text(json.dumps({'vulnerabilities': {kind: [entry]}}))


def test_a_finding_counts_only_for_a_case_of_its_kind(tmp_path):
    report(tmp_path, 'sqli', 'SQL Injection', 'BenchmarkTest00001')
    report(tmp_path, 'xss', 'SQL Injection', 'BenchmarkTest00002')
    cases = [('BenchmarkTest00001', 'sqli', True), ('BenchmarkTest00002', 'xss', True),
             ('BenchmarkTest00003', 'sqli', False)]
    assert dast.table(cases, dast.findings(tmp_path)) == {'sqli': [1, 0, 0, 1],
                                                          'xss': [0, 1, 0, 0]}


def test_a_category_without_a_report_fails(tmp_path, capsys):
    expected = tmp_path / 'expected.csv'
    expected.write_text('# name, category, real, cwe\nBenchmarkTest00001,sqli,true,89\n')
    assert dast.main(tmp_path, expected) == 1


def test_links_left_by_the_container_are_not_followed(tmp_path):
    reports = tmp_path / 'reports'
    reports.mkdir()
    target = tmp_path / 'target'
    target.write_text('untouched')
    (reports / 'summary.md').symlink_to(target)
    (reports / 'xss.json').symlink_to(target)
    report(reports, 'sqli', 'SQL Injection', 'BenchmarkTest00001')
    expected = tmp_path / 'expected.csv'
    expected.write_text('BenchmarkTest00001,sqli,true,89\n')
    assert dast.main(reports, expected) == 0
    assert target.read_text() == 'untouched'
