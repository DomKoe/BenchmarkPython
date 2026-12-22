"""The API description must send each value the way its source reads it."""
import pytest
import yaml

from generator.build import build, manifest_path
from generator.model import load_components, load_manifest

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
