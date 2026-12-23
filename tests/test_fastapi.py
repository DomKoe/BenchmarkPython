"""The FastAPI suite: its own cases, results and application."""
import collections
import functools
import json
import shutil
import subprocess
import sys
from xml.dom import minidom

import pytest

from conftest import ROOT, expected_results
from generator.build import build, layout, load_categories, manifest_path, results_name
from generator.generate import SUITES, differences, main
from generator.model import Component, label, load_components, load_manifest
from verify import probe
from verify.listeners import loopback_only

# Categories of the suite's results: all known to the BenchmarkUtils scorer.
SCORER = {'cmdi', 'codeinj', 'deserialization', 'hash', 'ldapi', 'pathtraver', 'redirect',
          'securecookie', 'sqli', 'trustbound', 'weakrand', 'xpathi', 'xss', 'xxe'}
ASYNCIO_FLOWS = {'async_await', 'async_gather_other'}
SOURCES = ['fastapi_query', 'fastapi_query_list', 'fastapi_query_params', 'fastapi_form',
           'fastapi_form_list', 'fastapi_header', 'fastapi_cookie', 'fastapi_path',
           'fastapi_upload', 'fastapi_body_field', 'fastapi_body_any', 'fastapi_request_json',
           'fastapi_int_query', 'fastapi_pattern_form']


@functools.cache
def suite():
    release, cases = load_manifest(manifest_path('fastapi'))
    return release, cases, load_components()


def source_of(case):
    return suite()[2].get('sources', case.source).meta


def sink_of(case):
    return suite()[2].get('sinks', case.sink).meta


def labelled(case):
    release, _, library = suite()
    return label(case, library, release['labelling'])


def find(source=None, sink=None, vulnerable=None, flow=None):
    for case in suite()[1]:
        if (source in (None, case.source) and sink in (None, case.sink)
                and flow in (None, case.flow)
                and vulnerable in (None, labelled(case))):
            return case
    raise AssertionError(f'no case with {source} {sink} {vulnerable} {flow}')


def test_the_suite_has_its_own_files():
    release = suite()[0]
    assert release['labelling'] == 'exploitability' and release['framework'] == 'fastapi'
    assert layout(release) == {'testcode': 'testcode_fastapi',
                               'crawler': 'data/benchmark-crawler-fastapi.xml',
                               'openapi': 'data/openapi-fastapi.yaml',
                               'metadata': 'data/case-metadata-fastapi.csv',
                               'results': 'expectedresults-fastapi-0.1.csv'}
    assert results_name(release) == 'expectedresults-fastapi-0.1.csv'
    mine = build(manifest_path('fastapi'))
    for other in ('extended', 'experimental'):
        shared = set(mine) & set(build(manifest_path(other)))
        assert all(path.startswith('helpers/generated/') for path in shared), shared


def test_acceptance_counts():
    _, cases, library = suite()
    assert min(case.number for case in cases) == 10001
    assert len(cases) >= 200
    categories = collections.Counter((sink_of(c)['category'], labelled(c)) for c in cases)
    names = {name for name, _ in categories}
    assert len(names) >= 8 and names <= SCORER
    assert all(categories[name, True] for name in names)
    assert all(categories[name, False] for name in names)
    assert len({source_of(c)['send'] for c in cases}) >= 6
    assert {c.source for c in cases} == set(SOURCES)
    assert {n for n in library.names('sources')
            if library.get('sources', n).meta.get('framework') == 'fastapi'} == set(SOURCES)


def test_every_new_sink_is_used_and_unsafe_shared_sinks_have_both_labels():
    _, cases, library = suite()
    new = {n for n in library.names('sinks') if n.startswith('fastapi_')}
    assert new <= {c.sink for c in cases}
    for sink in {c.sink for c in cases}:
        meta = library.get('sinks', sink).meta
        labels = {labelled(c) for c in cases if c.sink == sink}
        if meta['safety'] == 'safe':
            assert labels == {False}, sink
        elif meta.get('decides') == 'sink':
            assert labels == {True}, sink
        else:
            assert labels == {True, False}, sink


def test_components_are_only_paired_where_they_work():
    _, cases, _ = suite()
    for case in cases:
        source, sink = source_of(case), sink_of(case)
        if source.get('asynchronous'):
            assert case.flow not in ASYNCIO_FLOWS, case.name
        if 'only_categories' in source:
            assert sink['category'] in source['only_categories'], case.name
        assert not sink.get('needs_cross_site'), case.name
        assert source['framework'] == 'fastapi'


def test_every_controllable_source_has_both_labels():
    _, cases, library = suite()
    for name in SOURCES:
        labels = {labelled(c) for c in cases if c.source == name}
        controllable = library.get('sources', name).meta['controllable']
        assert labels == ({True, False} if controllable else {False}), name


def test_redirects_are_fed_only_as_the_main_suite_feeds_them():
    """Whether another site can make a victim send these is an open question."""
    for case in suite()[1]:
        if sink_of(case)['category'] == 'redirect':
            assert case.source not in ('fastapi_header', 'fastapi_cookie'), case.name


def test_no_vulnerable_reflection_needs_a_json_content_type():
    """Another site cannot make a victim's browser send one."""
    for case in suite()[1]:
        if (sink_of(case)['category'] in ('redirect', 'xss')
                and case.source in ('fastapi_body_field', 'fastapi_body_any')):
            assert not labelled(case), case.name


def test_a_flask_suite_refuses_a_fastapi_sink(tmp_path):
    manifest = tmp_path / 'mixed.yaml'
    manifest.write_text(
        "release: {version: '0.1', date: '2026-12-22'}\n"
        "cases:\n- {number: 1, group: redirect-00, source: form, flow: assign, "
        "sink: fastapi_redirect_direct, page: checkbox_form}\n")
    with pytest.raises(ValueError, match='framework'):
        build(manifest)


def test_every_fastapi_sink_says_which_framework_it_is_for():
    library = load_components()
    for name in library.names('sinks'):
        framework = library.get('sinks', name).meta.get('framework')
        assert (framework == 'fastapi') == name.startswith('fastapi_'), name


def test_no_attack_is_listed_twice():
    library = load_components()
    for name in library.names('sinks'):
        if not name.startswith('fastapi_'):
            continue
        attacks = [repr(a) for a in library.get('sinks', name).meta.get('attacks', [])]
        assert len(attacks) == len(set(attacks)), name


def test_run_directly_the_app_serves_tls_on_loopback_only():
    code = '''
import os, runpy, sys, types
def run(app, **options):
    assert options.pop('host') == '127.0.0.1' and options.pop('port') == 8443
    for name in ('ssl_certfile', 'ssl_keyfile'):
        assert os.path.getsize(options.pop(name)) > 0, name
    assert options == {}, options
    print('served')
sys.modules['uvicorn'] = types.SimpleNamespace(run=run)
runpy.run_path('app_fastapi.py', run_name='__main__')
'''
    result = subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True,
                            capture_output=True, text=True)
    assert result.stdout == 'served\n'


def test_sources_say_what_another_site_cannot_send():
    library = load_components()
    for name in SOURCES:
        meta = library.get('sources', name).meta
        cross = name not in ('fastapi_header', 'fastapi_cookie', 'fastapi_body_field',
                             'fastapi_body_any')
        assert meta.get('cross_site', True) is cross, name


def test_generated_code_uses_no_flask():
    for path, text in build(manifest_path('fastapi')).items():
        if path.startswith('testcode_fastapi/'):
            for word in ('flask', 'make_response', 'werkzeug', 'render_template'):
                assert word not in text.lower(), (path, word)


def test_a_flask_source_is_refused(tmp_path):
    manifest = tmp_path / 'mixed.yaml'
    manifest.write_text(
        "release: {suite: fastapi, framework: fastapi, version: '0.1', date: '2026-12-22'}\n"
        "cases:\n- {number: 10001, group: xss-00, source: form, flow: assign, "
        "sink: xss_concat, page: checkbox_form}\n")
    with pytest.raises(ValueError, match='framework'):
        build(manifest)


def test_stale_files_from_10000_on_are_found(tmp_path):
    stale = ['templates/web/a-00/BenchmarkTest10001.html',
             'templates/web/a-00/BenchmarkTest99999.html',
             'testcode_fastapi/BenchmarkTest10001.py']
    for path in stale:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / path).write_text('')
    assert differences({}, tmp_path, owned=SUITES['fastapi'])[1] == stale
    for name in ('extended', 'experimental'):
        assert differences({}, tmp_path, owned=SUITES[name])[1] == []


def test_check_covers_this_suite(capsys):
    assert main(['--check']) == 0
    stray = ROOT / 'testcode_fastapi' / 'BenchmarkTest19999.py'
    stray.write_text('')
    try:
        assert main(['--check']) == 1
    finally:
        stray.unlink()


def test_main_results_are_untouched_by_this_suite():
    assert all(int(name[-5:]) < 5000 for name in expected_results())


def test_handlers_use_no_undefined_names():
    result = subprocess.run(
        [sys.executable, '-m', 'pyflakes', str(ROOT / 'testcode_fastapi')],
        capture_output=True, text=True)
    assert [line for line in result.stdout.splitlines() if 'undefined name' in line] == []


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    """A workspace apart from the repository's testfiles/, and no way off loopback."""
    # The sinks and helpers use relative paths, and one helper rebuilds its database.
    for name in ('testfiles', 'helpers/resources'):
        shutil.copytree(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(probe, 'REPO', tmp_path)
    with loopback_only():
        yield


def outcome(case, library=None):
    release, _, default = suite()
    library = library or default
    return probe.verify(probe.handler_app(case, library), case, library,
                        load_categories(), release['labelling'])


def received(case, value):
    """What the source hands to the flow when value is sent."""
    library = suite()[2]
    seen = []
    app = probe.recording_app(case, library, lambda bar, param: seen.append(param))
    source = library.get('sources', case.source).meta
    _, status, _ = probe.observe(app, case, source, value,
                                 {'expect': 'unused'}, None)
    return status, seen


@pytest.mark.parametrize('name', [n for n in SOURCES
                                  if n not in ('fastapi_int_query', 'fastapi_pattern_form')])
def test_a_source_delivers_exactly_the_value_sent(isolated, name):
    value = "Ab ' \"<>/../%2f;+&=?#x"
    status, seen = received(find(source=name), value)
    assert (status, seen) == (200, [value])


def test_typed_sources_refuse_other_input(isolated):
    for name, good, bad in (('fastapi_int_query', '42', "42' OR '1'='1"),
                            ('fastapi_pattern_form', 'Hello', 'Hello<b>')):
        case = find(source=name)
        assert received(case, good) == (200, [good])
        assert received(case, bad) == (422, [])


def test_a_str_body_field_takes_no_other_json_type(isolated):
    assert received(find(source='fastapi_body_field'), {'$ne': None}) == (422, [])
    status, seen = received(find(source='fastapi_body_any'), {'$ne': None})
    assert (status, seen) == (200, [{'$ne': None}])


@pytest.mark.parametrize('content_type', ['text/plain', None])
@pytest.mark.parametrize('source, value', [('fastapi_body_field', ''),
                                           ('fastapi_body_any', ''),
                                           ('fastapi_request_json', 'sent')])
def test_only_request_json_reads_a_body_another_site_can_send(isolated, source, value,
                                                              content_type):
    case = find(source=source, flow='assign')
    seen = []
    app = probe.recording_app(case, suite()[2], lambda bar, param: seen.append(param))
    app.test_client().open(
        f'/benchmark/{case.group}/{case.name}', method='POST',
        data=json.dumps({case.name: 'sent'}).encode(), content_type=content_type)
    assert seen == [value]


@pytest.fixture
def sink_attacks_only(monkeypatch):
    """The category lists are for verify/run.sh, which runs them in the container."""
    monkeypatch.setattr(probe, 'attack_list',
                        lambda category, sink, checked: sink.get('attacks', []))


@pytest.mark.parametrize('source', SOURCES)
def test_each_source_is_confirmed_with_both_labels(isolated, source, sink_attacks_only):
    _, cases, _ = suite()
    mine = [c for c in cases if c.source == source
            and sink_of(c)['category'] in ('sqli', 'xss', 'redirect')]
    assert mine
    for vulnerable in (True, False):
        chosen = next((c for c in mine if labelled(c) is vulnerable), None)
        if chosen:
            assert outcome(chosen) == ('confirmed', ''), (chosen.name, chosen.sink)


@pytest.mark.parametrize('sink', ['fastapi_redirect_allowlist', 'fastapi_redirect_target_map',
                                  'fastapi_cookie_secure'])
def test_new_safe_sinks_withstand_their_attacks(isolated, sink, sink_attacks_only):
    for case in [c for c in suite()[1] if c.sink == sink]:
        assert outcome(case)[0] == 'confirmed', (case.name, case.source, case.flow)


def hits(case, values):
    """The values among these that succeed against the case."""
    library = suite()[2]
    sink, source, attack, _ = probe.prepare(case, library, load_categories(), 'exploitability')
    app = probe.handler_app(case, library)
    found = []
    for value in values:
        try:
            if probe.observe(app, case, source, value, attack, attack['check'])[0]:
                found.append(value)
        except probe.CannotSend:
            continue                        # the value cannot arrive, or nothing to judge
    return found


# What a validating parameter might let through: line ends, signs, spaces,
# other digits, other number spellings.
ODD = ['', 'Hello\n', '\nHello', 'Hel\nlo', 'Hello\r', 'a b', ' 7', '7 ', '7\n', '+7',
       '-7', '\u0661\u0662', '\uff17', '1_000', '7.0', '1e3', '0x10', 'Hello\u02bc']


def attacks_of(category):
    """Every attack listed for the category or for a sink in it."""
    library = suite()[2]
    listed = load_categories()[category]
    values = [listed['probe']['payload'], *listed.get('attacks', [])]
    for name in library.names('sinks'):
        sink = library.get('sinks', name).meta
        if sink['category'] == category:
            values += [*sink.get('attacks', []), *filter(None, [sink.get('probe', {}).get('payload')])]
    return values


def test_validating_sources_withstand_every_listed_attack(isolated):
    cases = [c for c in suite()[1] if 'only_categories' in source_of(c)]
    assert cases
    for case in cases:
        values = [probe.delivered(source_of(case), probe.substituted(v, case))
                  for v in attacks_of(sink_of(case)['category'])]
        assert hits(case, values + ODD) == [], (case.name, case.source, case.sink)


# Safe for text only: a boolean bound to an XPath variable matches every node.
STRINGS_ONLY = {'xpath_lxml_variables'}


def test_sinks_safe_only_for_text_are_not_given_anything_else():
    for case in suite()[1]:
        if case.sink in STRINGS_ONLY and suite()[2].get('flows', case.flow).meta['taint'] == 'preserves':
            assert 'structure' in source_of(case).get('cannot_carry', []), case.name


def test_every_safe_sink_withstands_values_that_are_not_strings(isolated):
    _, cases, _ = suite()
    chosen = {c.sink: c for c in cases if c.source == 'fastapi_body_any' and c.flow == 'assign'
              and sink_of(c)['safety'] == 'safe'}
    assert set(chosen) == ({c.sink for c in cases if sink_of(c)['safety'] == 'safe'}
                           - STRINGS_ONLY)
    for case in chosen.values():
        payload = probe.prepare(case, suite()[2], load_categories(), 'exploitability')[3]
        values = [[payload], {payload: 1}, {'a': payload}, [payload, 1], ['a', payload],
                  None, True, False, 0, 5, 1.5, [], {}]
        assert hits(case, values) == [], (case.name, case.sink)


def test_a_wrong_label_is_contradicted(isolated):
    library = suite()[2]
    case = find(sink='xss_concat', vulnerable=True)

    class Claims:
        def get(self, kind, name):
            component = library.get(kind, name)
            if kind != 'sinks':
                return component
            return Component(kind, name, {**component.meta, 'safety': 'safe'}, component.body)

    assert outcome(case, Claims())[0] == 'contradicted'


def test_markup_outside_an_html_response_does_not_count(isolated):
    library = suite()[2]
    case = find(sink='xss_concat', vulnerable=True)

    class Plain:
        def get(self, kind, name):
            component = library.get(kind, name)
            if kind != 'sinks':
                return component
            body = component.body.replace('return RESPONSE',
                                          'return PlainTextResponse(RESPONSE)')
            body = '\t\tfrom fastapi.responses import PlainTextResponse\n' + body
            return Component(kind, name, component.meta, body)

    assert outcome(case, Plain())[0] == 'contradicted'


@pytest.mark.parametrize('value', ['a\r\nb', 'a\x00b', '\u02bc'])
def test_header_values_a_server_refuses_are_not_sent(isolated, value):
    with pytest.raises(probe.CannotSend):
        received(find(source='fastapi_header'), value)


@pytest.mark.parametrize('value', ['.', '..', 'a\nb'])
def test_path_values_that_do_not_arrive_are_not_sent(isolated, value):
    with pytest.raises(probe.CannotSend):
        received(find(source='fastapi_path'), value)


def test_crawler_and_api_description_list_every_case():
    _, cases, _ = suite()
    files = build(manifest_path('fastapi'))
    tests = minidom.parseString(files['data/benchmark-crawler-fastapi.xml'])
    assert ([t.getAttribute('tcName') for t in tests.getElementsByTagName('benchmarkTest')]
            == [case.name for case in sorted(cases, key=lambda c: c.number)])
    assert all(f'/{case.group}/{case.name}' in files['data/openapi-fastapi.yaml']
               for case in cases)


def test_the_app_serves_every_case_and_nothing_outside_its_files():
    code = '''
from fastapi.testclient import TestClient
from app_fastapi import app
from generator.build import manifest_path
from generator.model import load_manifest

client = TestClient(app, follow_redirects=False)
cases = load_manifest(manifest_path('fastapi'))[1]
for case in cases:
    page = client.get(f'/benchmark/{case.group}/{case.name}.html')
    assert page.status_code == 200 and case.name in page.text, case.name
paths = {route.path.split('/{item')[0] for route in app.routes}
assert all(f'/benchmark/{c.group}/{c.name}' in paths for c in cases)
assert client.get('/benchmark/fastapi-sqli-Index.html').status_code == 200
assert client.get('/').status_code == 200
for name in ('..%2Fapp.py', '..%2F..%2Fapp.py', '%2E%2E/app.py', 'web/..%2F..%2Fapp.py'):
    assert client.get('/benchmark/' + name).status_code == 404, name
'''
    subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


def test_the_flask_app_does_not_load_this_suite():
    code = ('import sys\nfrom app import app\n'
            'assert not any("testcode_fastapi" in name for name in sys.modules)\n')
    subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


def test_report_has_a_section_for_the_suite():
    from verify.report import MARKER, render
    empty = {'totals': {'confirmed': 1, 'contradicted': 0, 'not verifiable': 0}, 'cases': [],
             'not_reached_by_crawler': [], 'safe_because_every_input_is_rejected': [],
             'unconfirmed_components': []}
    listed = {'not_verifiable': {}, 'not_reached_by_crawler': {}}
    expected = {**listed, 'experimental': listed, 'fastapi': listed}
    text = render(MARKER, empty, expected, empty, empty)
    assert '## FastAPI suite 0.1' in text
    assert 'data/benchmark-crawler-fastapi.xml' in text


@pytest.mark.parametrize('sink', ['cookie_secure', 'redirect_direct', 'ssti_flask_concat'])
def test_the_build_refuses_a_shared_sink_that_needs_flask(tmp_path, sink):
    category = load_components().get('sinks', sink).meta['category']
    extra = ", params: {sink0: '1000'}" if sink == 'cookie_secure' else ''
    manifest = tmp_path / 'mixed.yaml'
    manifest.write_text(
        "release: {suite: fastapi, framework: fastapi, version: '0.1', date: '2026-12-22'}\n"
        f"cases:\n- {{number: 10001, group: {category}-00, source: fastapi_query, flow: assign, "
        f"sink: {sink}, page: checkbox_form{extra}}}\n")
    with pytest.raises(ValueError, match=f'BenchmarkTest10001: sink {sink} needs Flask'):
        build(manifest)
