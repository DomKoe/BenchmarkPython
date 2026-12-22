"""Headers, manifest entries, pairings, unused components and the coverage report."""
import dataclasses
import re

import pytest

from conftest import ROOT
from generator import coverage, generate
from generator.build import build, check_pairing, manifest_path
from generator.model import Component, Library, load_components, load_manifest, parse_component
from generator.validate import check_component, unused_components

LIBRARY = load_components()
SUITES = {name: load_manifest(manifest_path(name))[1] for name in generate.SUITES}


@pytest.mark.parametrize('kind, header, message', [
    ('sources', '{controllable: true, send: form, colour: red}', 'unknown key .colour.'),
    ('sources', '{send: form}', 'missing key .controllable.'),
    ('sources', '{controllable: yes please, send: form}', 'controllable'),
    ('sources', '{controllable: true, send: pigeon}', 'send'),
    ('sources', '{controllable: true, send: form, handler: nope}', 'handler'),
    ('flows', '{taint: preserve}', 'taint'),
    ('flows', '{taint: preserves, cannot_carry: [structur]}', 'cannot_carry'),
    ('flows', '{taint: preserves, transform: html}', 'transform'),
    ('flows', '{taint: preserves, exploitability: {tint: drops}}', 'unknown key .tint.'),
    ('sinks', '{category: xs, safety: safe}', 'category'),
    ('sinks', '{category: xss, safety: unsfe}', 'safety'),
    ('sinks', '{category: xss, safety: safe, probe: {payloat: x}}', 'payloat'),
    ('pages', '{title: x}', 'unknown key .title.'),
    ('helpers', '[module]', 'mapping'),
])
def test_a_bad_header_is_refused(kind, header, message, tmp_path):
    path = tmp_path / 'thing.j2'
    path.write_text(f'---\n{header}\n---\n')
    library = Library()
    library.add(parse_component(kind, path))
    with pytest.raises(ValueError, match=f'{kind}/thing.*{message}'):
        check_component(library.get(kind, 'thing'), library)


ENTRY = 'number: 1, group: xss-00, source: form, flow: assign, sink: xss_fstring, page: p'
RELEASE = "release: {version: '9', date: '2026-12-22'}\n"


@pytest.mark.parametrize('text, message', [
    (RELEASE + 'cases:\n- {' + ENTRY + ', colour: red}\n', 'case 1: unknown key .colour.'),
    (RELEASE + 'cases:\n- {number: 1}\n', 'case 1: missing key'),
    (RELEASE + 'cases:\n- {' + ENTRY.replace('1,', "'1',") + '}\n', 'number'),
    (RELEASE + 'cases:\n- {' + ENTRY + ', params: {flow9: x}}\n', 'flow9'),
    (RELEASE + 'cases:\n- {' + ENTRY + ', header: nope}\n', 'header'),
    ("release: {version: '9', date: d, labeling: pattern}\ncases: []\n", 'labeling'),
    ("release: {version: '9', date: d, labelling: nope}\ncases: []\n", 'labelling'),
    (RELEASE + 'case: []\ncases: []\n', 'unknown key .case.'),
    (RELEASE, 'missing key .cases.'),
])
def test_a_bad_manifest_is_refused(text, message, tmp_path):
    path = tmp_path / 'one.yaml'
    path.write_text(text)
    with pytest.raises(ValueError, match=f'one.yaml.*{message}'):
        load_manifest(path)


def real(**wanted):
    return next(c for cases in SUITES.values() for c in cases
                if all(getattr(c, k) == v for k, v in wanted.items()))


@pytest.mark.parametrize('case, changes, message', [
    (dict(source='json_body', flow='none'), dict(flow='direct'), 'param'),
    (dict(source='json_body', flow='none'), dict(flow='assign'), 'param'),
    (dict(source='form', flow='assign'), dict(flow='none'), 'bar'),
    (dict(source='raw_stream'), dict(flow='assign'), 'stream'),
    (dict(source='raw_stream'), dict(sink='xss_fstring'), 'stream'),
    (dict(sink='cookie_computed_flag'), dict(source='form'), 'flag'),
    (dict(sink='cookie_computed_flag', source='header_flag'), dict(params={'sink0': 'x'}), 'sink0'),
    (dict(sink='cookie_computed_flag'), dict(source='header_flag_string'), 'flag'),
    (dict(sink='cookie_header_string'), dict(source='header_flag'), 'set_cookie'),
    (dict(source='header_flag'), dict(sink='xss_fstring'), 'flag'),
    (dict(source='header_flag'), dict(flow='assign'), 'flag'),
    (dict(source='fastapi_request_json'), dict(flow='async_await'), 'asyncio'),
    (dict(source='fastapi_request_json'), dict(flow='async_gather_other'), 'asyncio'),
    (dict(source='form'), dict(flow='nope'), 'nope'),
])
def test_an_invalid_pairing_is_refused(case, changes, message):
    with pytest.raises(ValueError, match=message):
        check_pairing(dataclasses.replace(real(**case), **changes), LIBRARY)


def test_every_existing_case_is_a_valid_pairing():
    for cases in SUITES.values():
        for case in cases:
            check_pairing(case, LIBRARY)


def test_build_refuses_an_invalid_pairing(tmp_path):
    path = tmp_path / 'one.yaml'
    path.write_text(RELEASE + 'cases:\n- {' + ENTRY.replace('assign', 'none') + '}\n')
    with pytest.raises(ValueError, match='BenchmarkTest00001.*bar'):
        build(path)


@pytest.mark.parametrize('name', LIBRARY.names('sources'))
def test_a_source_header_says_which_variable_its_template_sets(name):
    component = LIBRARY.get('sources', name)
    text = component.body + '\n'.join(component.meta.get('signature', []))
    sets = {v for v in ('param', 'bar') if re.search(rf'(^\s*|["\'])({v})\s*[=:]', text, re.M)}
    if 'flag' in component.meta:
        assert not sets
        word = component.meta['flag'].split()[-1]
        assert re.search(rf'^\s*{word}\b.*=', text, re.M)
    else:
        assert sets == {'bar' if component.meta.get('gives') == 'bar' else 'param'}


def test_every_component_is_used_and_an_extra_one_is_reported():
    cases = [case for suite in SUITES.values() for case in suite]
    assert unused_components(LIBRARY, cases) == []
    library = load_components()
    library.add(Component('sinks', 'spare', {'category': 'xss', 'safety': 'safe'}, ''))
    library.add(Component('helpers', 'spare', {}, ''))
    assert unused_components(library, cases) == ['helpers/spare', 'sinks/spare']
    assert unused_components(library, cases,
                             {'helpers/spare': 'why', 'sinks/spare': 'why'}) == []


def test_an_exception_for_a_used_component_is_reported():
    cases = [case for suite in SUITES.values() for case in suite]
    assert unused_components(LIBRARY, cases, {'sources/form': 'why'}) == [
        'sources/form (listed as unused, but a case uses it)']


def test_the_coverage_report_lists_every_triple_the_same_way_each_time():
    report = coverage.report(SUITES, LIBRARY)
    assert report == coverage.report(
        {name: list(reversed(cases)) for name, cases in SUITES.items()}, LIBRARY)
    for name, cases in SUITES.items():
        section = report.split(f'\n## {name}\n')[1].split('\n## ')[0]
        rows = re.findall(r'^\| `(\w+)` \| `(\w+)` \| (.*) \|$', section, re.M)
        listed = {(source, flow, sink) for sink, source, flows in rows
                  for flow in re.findall(r'`(\w+)`', flows)}
        assert listed == {(c.source, c.flow, c.sink) for c in cases}


def test_check_covers_the_report_only_when_every_suite_is_built(monkeypatch):
    seen = []
    monkeypatch.setattr(generate, 'differences',
                        lambda files, owned: seen.append(files) or ([], []))
    generate.main(['--check'])
    generate.main(['--check', '--manifest', 'fastapi'])
    assert [('docs/coverage.md' in files) for files in seen] == [True, False]
    assert seen[0]['docs/coverage.md'] == (ROOT / 'docs' / 'coverage.md').read_text('utf-8')


@pytest.mark.parametrize('header, message', [
    ('{taint: preserves, taint: drops}', 'repeated key .taint.'),
    ('{taint: preserves, exploitability: {taint: drops, taint: drops}}', 'repeated key'),
    ('{taint: preserves', 'expected'),
])
def test_a_header_that_is_not_sound_yaml_is_refused_with_its_path(header, message, tmp_path):
    path = tmp_path / 'thing.j2'
    path.write_text(f'---\n{header}\n---\n')
    with pytest.raises(ValueError, match=rf'(?s)thing\.j2.*{message}'):
        parse_component('flows', path)


def test_a_header_that_never_ends_is_refused_with_its_path(tmp_path):
    path = tmp_path / 'thing.j2'
    path.write_text('---\n{taint: preserves}\n')
    with pytest.raises(ValueError, match=r'thing\.j2.*YAML header'):
        parse_component('flows', path)


@pytest.mark.parametrize('text, message', [
    (RELEASE + 'cases:\n- {' + ENTRY + ', flow: none}\n', 'repeated key .flow.'),
    (RELEASE + 'cases: []\ncases: []\n', 'repeated key .cases.'),
    (RELEASE + 'cases: [\n', 'expected'),
    ("release: {version: '9'}\ncases: []\n", 'missing key .date.'),
    ('cases: []\n', 'missing key .version.'),
])
def test_an_unsound_manifest_is_refused_with_its_path(text, message, tmp_path):
    path = tmp_path / 'one.yaml'
    path.write_text(text)
    with pytest.raises(ValueError, match=rf'(?s)one\.yaml.*{message}'):
        load_manifest(path)


@pytest.mark.parametrize('kind, header, message', [
    ('sources', '{controllable: true, send: form, probe: {payload: x}}', 'probe'),
    ('sources', '{controllable: true, send: form, exploitability: {probe: {benign: x}}}',
     'probe'),
    ('sinks', '{category: xss, safety: safe, probe: {xss: {benign: x}}}', 'probe'),
    ('sinks', '{category: xss, safety: safe, undone_probe: {xss: {benign: x}}}',
     'undone_probe'),
    ('sinks', '{category: xss, safety: safe, exploitability: {probe: {xss: {}}}}', 'probe'),
    ('sinks', '{category: [xss], safety: safe}', 'category'),
    ('flows', '{taint: preserves, transform: 5}', 'transform'),
    ('flows', '{taint: preserves, transform: {markup: 1}}', 'transform'),
])
def test_a_value_of_the_wrong_shape_is_refused(kind, header, message, tmp_path):
    test_a_bad_header_is_refused(kind, header, message, tmp_path)


def one_yaml(tmp_path, *entries, head=RELEASE, name='one.yaml'):
    path = tmp_path / name
    path.write_text(head + 'cases:\n' + ''.join(f'- {{{entry}}}\n' for entry in entries))
    return path


def matrix(start=10, count=8, source='[form, cookie]', flow='[assign, list]',
           sink='[xss_fstring, xss_html_escape]', more=''):
    return (f'start: {start}, count: {count}, group: xss-00, source: {source}, flow: {flow}, '
            f'sink: {sink}, page: p{more}')


def test_a_matrix_expands_source_first_and_sink_last(tmp_path):
    _, cases = load_manifest(one_yaml(tmp_path, matrix(more=', params: {sink0: x}')))
    assert [(c.number, c.source, c.flow, c.sink) for c in cases] == [
        (10 + i, source, flow, sink) for i, (source, flow, sink) in enumerate(
            (a, b, c) for a in ('form', 'cookie') for b in ('assign', 'list')
            for c in ('xss_fstring', 'xss_html_escape'))]
    assert cases[0].params == cases[1].params == {'sink0': 'x'}
    assert cases[0].params is not cases[1].params


def test_appending_a_source_keeps_the_numbers(tmp_path):
    short = load_manifest(one_yaml(tmp_path, matrix()))[1]
    longer = load_manifest(one_yaml(tmp_path, matrix(count=12, source='[form, cookie, header]')))[1]
    assert longer[:8] == short


def test_a_matrix_builds_the_same_files_as_its_cases_written_out(tmp_path):
    case = real(source='form', flow='assign')
    shared = f'group: {case.group}, page: {case.page}, default: x'
    written = one_yaml(tmp_path, *(
        f'number: {n}, {shared}, source: form, flow: {flow}, sink: {case.sink}'
        for n, flow in ((10, 'assign'), (11, 'direct'))), name='written.yaml')
    short = one_yaml(tmp_path, f'start: 10, count: 2, {shared}, source: [form], '
                               f'flow: [assign, direct], sink: [{case.sink}]')
    assert build(short, LIBRARY) == build(written, LIBRARY)


@pytest.mark.parametrize('entry, message', [
    (matrix(count=7), 'count is 7, but the lists make 8 cases.*append only'),
    (matrix().replace('count: 8, ', ''), "missing key 'count'"),
    (matrix().replace('start: 10, ', ''), "missing key 'start'"),
    (matrix(more=', number: 3'), "unknown key 'number'"),
    (matrix(start="'10'"), 'bad value for start'),
    (matrix(start=0), 'bad value for start'),
    (matrix(count='true'), 'bad value for count'),
    (matrix(source='form'), 'bad value for source'),
    (matrix(source='[]', count=0), 'bad value for'),
    (matrix(flow='[assign, assign]'), 'bad value for flow'),
    (matrix(sink='[1, 2]'), 'bad value for sink'),
    (matrix(more=', colour: red'), "unknown key 'colour'"),
])
def test_a_bad_matrix_is_refused(entry, message, tmp_path):
    with pytest.raises(ValueError, match=f'one.yaml: matrix.*{message}'):
        load_manifest(one_yaml(tmp_path, entry))


@pytest.mark.parametrize('entries', [
    (matrix(), ENTRY.replace('1,', '17,')),
    (matrix(), matrix(start=17)),
])
def test_overlapping_numbers_are_refused(entries, tmp_path):
    with pytest.raises(ValueError, match='duplicate case numbers: 17'):
        load_manifest(one_yaml(tmp_path, *entries))


def test_a_matrix_may_not_overlap_the_extended_manifest(tmp_path):
    one_yaml(tmp_path, ENTRY.replace('1,', '12,'), name='base.yaml')
    path = one_yaml(tmp_path, matrix(), head=RELEASE + 'extends: base.yaml\n')
    with pytest.raises(ValueError, match='duplicate case numbers: 12'):
        load_manifest(path)


def test_an_invalid_combination_in_a_matrix_is_refused_by_case(tmp_path):
    case = real(source='form', flow='assign')
    path = one_yaml(tmp_path, f'start: 10, count: 2, group: {case.group}, page: {case.page}, '
                              f'source: [form, raw_stream], flow: [assign], sink: [{case.sink}]')
    with pytest.raises(ValueError, match='BenchmarkTest00011: raw_stream, assign'):
        build(path, LIBRARY)
