"""The API description must send each value the way its source reads it."""
import json
from xml.dom import minidom

import pytest
import yaml

from generator.build import build, manifest_path
from generator.model import load_components, load_manifest
from verify.probe import crawler_entries, crawler_request

# send channel of a source -> (method, where OpenAPI must describe the value)
EXPECTED = {
    'cookie': ('post', 'cookie'),
    'form': ('post', 'body'),
    'form_key': ('post', 'body'),
    'header': ('post', 'header'),
    'environ_header': ('post', 'header'),
    'session_header': ('get', 'header'),   # only the GET handler stores it
    'query': ('get', 'query'),
    'upload': ('post', 'multipart/form-data'),
    'json': ('post', 'application/json'),
}


def locations(operation):
    found = {p['in'] for p in operation.get('parameters', [])}
    for content_type in operation.get('requestBody', {}).get('content', {}):
        found.add('body' if content_type == 'application/x-www-form-urlencoded' else content_type)
    return found


@pytest.fixture(scope='module')
def described():
    spec = yaml.safe_load(build(manifest_path('extended'))['data/openapi.yaml'])
    return spec['paths']


def test_openapi_matches_how_each_source_reads_input(described):
    library = load_components()
    _, cases = load_manifest(manifest_path('extended'))
    wrong = {}
    for case in cases:
        send = library.get('sources', case.source).meta['send']
        if send not in EXPECTED or case.source in ('constant_value', 'path_segment'):
            continue                       # these two read nothing the client sends
        method, where = EXPECTED[send]
        operations = described[f'/{case.group}/{case.name}']
        if method not in operations or where not in locations(operations[method]):
            wrong.setdefault((case.source, case.page), []).append(case.name)
    assert {key: len(names) for key, names in wrong.items()} == {}


def test_json_cases_give_the_crawler_a_parameter():
    document = minidom.parseString(
        build(manifest_path('extended'))['data/benchmark-crawler-http.xml'])
    entries = {t.getAttribute('tcName'): t for t in document.getElementsByTagName('benchmarkTest')}
    _, cases = load_manifest(manifest_path('extended'))
    cases = [case for case in cases if case.page == 'json_post']
    assert cases
    for case in cases:
        entry = entries[case.name]
        assert entry.getAttribute('tcType') == 'SPRINGWS', case.name
        params = [(n.getAttribute('name'), n.getAttribute('value'))
                  for n in entry.getElementsByTagName('formparam')]
        assert [name for name, _ in params] == [case.name], case.name


def test_crawler_request_for_springws_builds_json_as_the_crawler_does():
    _, cases = load_manifest(manifest_path('extended'))
    case = next(case for case in cases if case.page == 'json_post')
    entry = {'tcType': 'SPRINGWS', 'getparam': [], 'header': [], 'cookie': [],
             'formparam': [(case.name, case.default), ('other', 'x')]}

    request = crawler_request(entry, case, 'a"b\\c')

    assert request['method'] == 'POST'
    assert request['headers'] == {'Content-Type': 'application/json'}
    assert request['query_string'] == ''
    # Only the double quote is escaped; the backslash goes out as it is.
    assert request['data'] == f'{{"{case.name}":"a\\"b\\c","other":"x"}}'.encode()


def test_springws_entries_give_the_server_the_default_value():
    """Build each body from the XML as SpringTestCaseRequest does, then parse it."""
    entries = crawler_entries()
    _, cases = load_manifest(manifest_path('extended'))
    cases = {case.name: case for case in cases}
    spring = {name: entry for name, entry in entries.items() if entry['tcType'] == 'SPRINGWS'}
    assert spring
    for name, entry in spring.items():
        body = '{' + ','.join('"%s":"%s"' % (key, value.replace('"', '\\"'))
                              for key, value in entry['formparam']) + '}'
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError as error:
            pytest.fail(f'{name}: {error}')
        assert parsed == {name: cases[name].default}, name


def test_crawler_request_finds_the_slot_of_an_escaped_default():
    _, cases = load_manifest(manifest_path('extended'))
    case = next(case for case in cases if case.page == 'json_post' and '\n' in case.default)
    entry = crawler_entries()[case.name]

    request = crawler_request(entry, case, 'PROBE')

    assert request['data'] == f'{{"{case.name}":"PROBE"}}'.encode()
