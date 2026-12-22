"""The generated part of docs/verification-results.md."""
import pytest

from verify import report

PROSE = f'{report.MARKER}\n\n## By hand\n\nKept  as written.  \n'


def results(**change):
    cases = [
        dict(case='BenchmarkTest00001', source='header_flag', flow='none',
             sink='cookie_computed_flag', vulnerable=False, outcome='not verifiable',
             detail='detail from the probe'),
        dict(case='BenchmarkTest00002', source='form', flow='assign',
             sink='sqli_string_format', vulnerable=True, outcome='confirmed', detail=''),
    ]
    return {'totals': {'confirmed': 1, 'contradicted': 0, 'not verifiable': 1},
            'unconfirmed_components': ['sources/header_flag'],
            'safe_because_every_input_is_rejected': ['BenchmarkTest00003'],
            'not_reached_by_crawler': ['BenchmarkTest00002'],
            'cases': cases, **change}


EXPECTED = {'not_verifiable': {'BenchmarkTest00001': 'the listed reason'},
            'not_reached_by_crawler': {}}


def test_the_prose_is_kept_and_the_counts_are_replaced():
    text = report.render('old counts\n' + PROSE, results(), EXPECTED)
    assert text.endswith(PROSE)
    assert 'old counts' not in text
    assert '| Confirmed | 1 |' in text
    assert 'the listed reason: 00001.' in text
    assert 'detail from the probe' not in text


def test_a_second_run_changes_nothing():
    text = report.render(PROSE, results(), EXPECTED)
    assert report.render(text, results(), EXPECTED) == text


def test_an_unlisted_case_is_shown_as_unlisted():
    text = report.render(PROSE, results(), EXPECTED)
    assert 'not listed in verify/expected.yaml: 00002.' in text


@pytest.mark.parametrize('document', ['prose only\n', PROSE + PROSE])
def test_the_marker_must_occur_once(document):
    with pytest.raises(ValueError, match='marker'):
        report.render(document, results(), EXPECTED)


def test_components_without_a_vulnerable_case_are_told_apart():
    def case(source, sink, vulnerable, outcome):
        return dict(source=source, flow='assign', sink=sink, vulnerable=vulnerable,
                    outcome=outcome)
    all_safe, unconfirmed = report.without_vulnerable_case([
        case('header_flag', 'cookie_computed_flag', False, 'confirmed'),
        case('form', 'sqli_string_format', True, 'not verifiable')])
    assert all_safe == '`sources/header_flag`, `sinks/cookie_computed_flag`'
    assert unconfirmed == ('`sources/form`, `flows/assign`, '
                           '`sinks/sqli_string_format`')


def test_the_experimental_suite_has_a_section_of_its_own():
    case = dict(case='BenchmarkTest05001', source='form', flow='assign', sink='nosqli_str_value',
                vulnerable=False, outcome='confirmed', detail='')
    other = results(totals={'confirmed': 1234, 'contradicted': 0, 'not verifiable': 0},
                    not_reached_by_crawler=['BenchmarkTest05002'], cases=[case],
                    safe_because_every_input_is_rejected=[])
    expected = {**EXPECTED, 'experimental': {
        'not_verifiable': {}, 'not_reached_by_crawler': {'BenchmarkTest05002': 'an object'}}}

    text = report.render(PROSE, results(), expected, other)

    main_part, section = text.split('## Experimental suite 0.1')
    assert '1,234' not in main_part
    assert '| Confirmed | 1,234 |' in section
    assert 'an object: 05002.' in section
    assert text.endswith(PROSE)
    assert report.render(text, results(), expected, other) == text


def test_the_run_over_http_is_counted_and_its_differences_explained():
    first = results()
    second = results(not_probed=['BenchmarkTest00657'])
    second['cases'][1] = {**second['cases'][1], 'skipped': 1}
    listed = {'BenchmarkTest00002': {'differs': ['skipped'], 'reason': 'the listed difference'}}

    text = report.render(PROSE, first, {**EXPECTED, 'http': listed},
                         served={'extended': second})

    section = text.split('## Over HTTP')[1]
    assert '| Suite | Cases compared |' in section
    assert '| extended | 2 | 1 | 1 |' in section
    assert 'Not probed: 00657.' in section
    assert 'the listed difference (skipped): 00002.' in section
    assert text.endswith(PROSE)


def test_no_difference_over_http_is_said_so():
    text = report.render(PROSE, results(), EXPECTED, served={'extended': results(not_probed=[])})
    section = text.split('## Over HTTP')[1]
    assert 'No case differs' in section
    assert 'Not probed: none.' in section


@pytest.mark.parametrize('change, listed', [
    ({'skipped': 1}, {}),                                           # a difference not listed
    ({}, {'BenchmarkTest00002': {'differs': ['skipped'], 'reason': 'r'}})])      # none found
def test_reports_that_do_not_match_the_list_are_not_written_up(change, listed):
    second = results(not_probed=[])
    second['cases'][1] = {**second['cases'][1], **change}
    with pytest.raises(ValueError, match='BenchmarkTest00002'):
        report.render(PROSE, results(), {**EXPECTED, 'http': listed},
                      served={'extended': second})
