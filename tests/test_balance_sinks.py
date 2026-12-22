"""The sinks added to balance the categories: the safe ones hold, the rest work."""
import shutil

import pytest

from conftest import ROOT
from generator.build import load_categories
from generator.model import Case, load_components
from verify import probe

# new safe sink: an unsafe sink of its category that its attacks are aimed at
SAFE = {
    'sqli_quoted_literal': 'sqli_string_format',
    'sqli_column_map': 'sqli_numeric_quotes',
    'sqli_int_cast': 'sqli_numeric_quotes',
    'cmdi_quote_word': 'cmdi_shell_string',
    'cmdi_positional': 'cmdi_shell_string',
    'xxe_lxml_no_entities': 'xxe_lxml_resolve_entities',
    'xxe_elementtree': 'xxe_lxml_resolve_entities',
    'ldapi_filter_escape': 'ldapi_dn_escape_filter',
    'ldapi_character_allowlist': 'ldapi_uid_filter',
    'trust_theme_lookup': 'trust_session_html',
    'trust_request_scope': 'trust_session_history',
    'redirect_target_map': 'redirect_direct',
}
UNSAFE = ('sqli_numeric_quotes', 'cmdi_quote_nested', 'xxe_lxml_resolve_entities',
          'ldapi_dn_escape_filter', 'trust_session_html', 'trust_session_history',
          'redirect_leading_slash')


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """observe() writes to testfiles/, which must not be the repository's."""
    monkeypatch.chdir(ROOT)                             # the sinks use relative paths
    (tmp_path / 'testfiles').mkdir()
    (tmp_path / 'helpers' / 'resources').mkdir(parents=True)
    shutil.copy(ROOT / 'helpers' / 'resources' / 'xxe.txt', tmp_path / 'helpers' / 'resources')
    monkeypatch.setattr(probe, 'REPO', tmp_path)


def handler(sink, source='form'):
    """(app, a function that sends it one value) for this source and sink."""
    library, categories = load_components(), load_categories()
    case = Case(number=90000, group=f"{library.get('sinks', sink).meta['category']}-00",
                source=source, flow='assign', sink=sink, page='json_post', params={'sink0': '1000'})
    app = probe.handler_app(case, library)
    meta, _, check, payload = probe.prepare(case, library, categories, 'exploitability')
    carrier = library.get('sources', source).meta

    def send(value):
        value = probe.delivered(carrier, probe.substituted(value, case))
        return probe.observe(app, case, carrier, value, check, check['check'])

    return meta, check, payload, send, categories[meta['category']]


@pytest.mark.parametrize('source', ['form', 'json_body_param', 'cookie'])
@pytest.mark.parametrize('sink', SAFE)
def test_no_attack_works_against_a_safe_sink(sink, source):
    meta, check, payload, send, category = handler(sink, source)
    assert meta['safety'] == 'safe' and meta['attacks']
    for attack in [category['probe']['payload'], payload, *meta['attacks']]:
        hit, status, _ = send(attack)
        assert (hit, status < 500) == (False, True), (attack, status)


@pytest.mark.parametrize('sink', SAFE)
def test_the_attacks_of_a_safe_sink_can_work(sink):
    """Against an unsafe sink of the category, so a failure above means something."""
    meta = load_components().get('sinks', sink).meta
    send = handler(SAFE[sink])[3]
    assert any(send(attack)[0] for attack in meta['attacks'])


@pytest.mark.parametrize('sink', UNSAFE)
def test_an_unsafe_sink_fires_on_its_payload_only(sink):
    """Vulnerable cases are never sent the harmless value by the verifier."""
    meta, check, payload, send, _ = handler(sink)
    assert meta['safety'] == 'unsafe'
    hit, status, body = send(check['benign'])
    assert (hit, status < 400) == (False, True)
    assert not any(text in body for text in probe.error_texts(meta))
    assert send(payload)[0]


@pytest.mark.parametrize('value', ['//evil.example/', '/\\evil.example', 'home@evil.example',
                                   ['https://evil.example/'], None])
def test_the_target_map_redirects_only_to_its_targets(value):
    library = load_components()
    case = Case(number=90000, group='redirect-00', source='json_body_param', flow='assign',
                sink='redirect_target_map', page='json_post')
    client = probe.handler_app(case, library).test_client()
    response = client.post(f'/benchmark/{case.group}/{case.name}', json={case.name: value})
    assert response.headers['Location'] in ('/benchmark/', 'https://google.com/')
