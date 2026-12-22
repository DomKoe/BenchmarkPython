"""The attacks sent to safe cases: their oracles, errors, lists and arrival.

Nothing here runs a benchmark sink; verify/run.sh sends the attacks and checks
in the container that each one can succeed somewhere.
"""
import json

import flask
import pytest

from generator.build import load_categories, manifest_path
from generator.model import Case, Component, Library, label, load_components, load_manifest, meta
from test_verify import after_flow
from verify import probe

SUITES = ('extended', 'experimental', 'fastapi')


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    (tmp_path / 'testfiles').mkdir()
    monkeypatch.setattr(probe, 'REPO', tmp_path)


# Where a browser ends up, for a page served from https://localhost/.
@pytest.mark.parametrize('location, host', [
    ('https://evil.example/', 'evil.example'),
    ('//evil.example/', 'evil.example'),
    ('/\\evil.example/', 'evil.example'),
    ('https://google.com@evil.example/', 'evil.example'),
    ('https://evil.example\\@google.com/', 'evil.example'),
    ('HTTPS://EVIL.EXAMPLE./', 'evil.example'),
    ('http:evil.example', 'evil.example'),
    ('http:/evil.example', 'evil.example'),
    ('https:////evil.example', 'evil.example'),
    ('/\t/evil.example/', 'evil.example'),
    ('  https://evil%2Eexample:443/x', 'evil.example'),
    ('https:evil.example', None),           # same scheme: a relative path
    ('https://google.com%5C@evil.example/', 'evil.example'),
    ('https://evil.example%5C@google.com/', 'google.com'),
    ('https://google.com/?//evil.example', 'google.com'),
    ('https://google.com#@evil.example', 'google.com'),
    ('/%5Cevil.example', None),
    ('/benchmark/', None),
    ('', None),
])
def test_redirect_targets_are_resolved_like_a_browser(location, host):
    assert probe.browser_host(location) == host


@pytest.mark.parametrize('body, live', [
    ('<script>PROBE</script>', True),
    ('<ScRiPt >PROBE</sCrIpT>', True),
    ('<img src=x onerror=PROBE>', True),
    ('<svg/onload="PROBE">', True),
    ('<a href="javascript:PROBE">x</a>', True),
    ('&lt;script&gt;PROBE&lt;/script&gt;', False),
    ('<p>PROBE</p>', False),
    ('<img alt="onerror=PROBE">', False),
    ('<textarea><script>PROBE</script></textarea>', False),
])
def test_markup_counts_when_a_browser_would_run_it(body, live):
    assert probe.runs_marker(body, 'PROBE') is live


CASE = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')
CATEGORIES = {'xss': {'probe': {'payload': '<b>', 'benign': 'hello', 'check': 'body',
                                'expect': '<b>'},
                      'attacks': ['boom']}}


def judge(sink_body, flow_body='\t\tbar = param\n', taint='preserves', **sink):
    """verify() for a safe case rendered from these components."""
    library = Library()
    library.add(load_components().get('handlers', 'passthrough'))
    library.add(Component('sources', 's', {'controllable': True, 'send': 'form'},
                          '\t\tRESPONSE = ""\n\t\tparam = request.form.get("{@ test @}", "")\n'))
    library.add(Component('flows', 'f', {'taint': taint}, flow_body))
    library.add(Component('sinks', 'k', {'category': 'xss', 'safety': 'safe', **sink},
                          sink_body))
    app = probe.handler_app(CASE, library)
    return probe.verify(app, CASE, library, CATEGORIES)


RAISES_ON_BOOM = ('\t\tif {@ value @} == "boom":\n\t\t\traise KeyError("boom")\n'
                  '\t\treturn "ok"\n')


def test_an_attack_that_ends_in_an_unexplained_error_confirms_nothing():
    outcome, detail = judge(RAISES_ON_BOOM)
    assert outcome == 'not verifiable'
    assert "KeyError" in detail and 'boom' in detail


def test_a_declared_error_is_a_refusal():
    assert judge(RAISES_ON_BOOM, raises=['KeyError']) == ('confirmed', '')
    assert judge(RAISES_ON_BOOM, raises=['TypeError'])[0] == 'not verifiable'


def test_an_error_before_the_sink_is_a_refusal():
    flow = '\t\tif param == "boom":\n\t\t\traise KeyError("boom")\n\t\tbar = param\n'
    assert judge('\t\treturn "ok"\n', flow) == ('confirmed', '')


def test_an_error_of_a_sink_that_gets_no_client_value_is_a_refusal():
    sink = ('\t\tif request.form.get("BenchmarkTest00001") == "boom":\n'
            '\t\t\traise KeyError("boom")\n\t\tif {@ value @}: return "ok"\n')
    # The sink above reads the request itself, so nothing shows what it gets.
    assert judge(sink, '\t\tbar = "x"\n', 'drops')[0] == 'not verifiable'


@pytest.mark.parametrize('kind', ['header', 'referer', 'environ_header', 'session_header'])
# The shipped server's behaviour; see tests/test_served.py.
@pytest.mark.parametrize('value', ['a\rb', 'a\nb', '\u02bc'])
def test_what_a_server_refuses_in_a_header_is_not_sent(kind, value):
    with pytest.raises(probe.CannotSend):
        probe.request_for(CASE, {'send': kind}, value)


def lists():
    for name, category in load_categories().items():
        yield name, 'attacks', category['attacks']
        for check, values in category.get('attacks_by_check', {}).items():
            yield name, check, values


@pytest.mark.parametrize('category, kind, attacks', lists())
def test_each_category_lists_at_least_six_attacks(category, kind, attacks):
    assert len(attacks) >= 6
    assert len({repr(a) for a in attacks}) == len(attacks)


@pytest.mark.parametrize('category, kind, attacks', lists())
def test_no_attack_carries_the_text_that_would_show_success(category, kind, attacks):
    """An answer that only repeats the input must not count."""
    checked = load_categories()[category]['probe']
    # A deserialization or NoSQL sink answers with data, never with its input,
    # and its attacks have to name that data.
    if kind != 'attacks' or checked['check'] != 'body' or category in (
            'xss', 'deserialization', 'nosqli'):
        return
    assert not [a for a in attacks if checked['expect'] in json.dumps(a)]


def test_every_sink_observed_another_way_has_its_own_list():
    library, categories = load_components(), load_categories()
    for name in library.names('sinks'):
        sink = meta(library, 'sinks', name, 'exploitability')
        category = categories[sink['category']]
        check = sink.get('probe', {}).get('check', category['probe']['check'])
        if check != category['probe']['check']:
            assert check in category.get('attacks_by_check', {}), name


# Flow and sink pairs that fewer than six attacks come out of, with the reason.
FEW_SURVIVE = {}

# Flows that rewrite the value, so it cannot come out as it went in.
REWRITES = {'html_escape', 'esapi_escape', 'markupsafe_escape'}


def preserving_safe_cases():
    """One safe case for each flow and sink whose client value reaches the sink."""
    library = load_components()
    found = {}
    for suite in SUITES:
        release, cases = load_manifest(manifest_path(suite))
        rule = release.get('labelling', 'pattern')
        for case in cases:
            sink = meta(library, 'sinks', case.sink, rule)
            flow = meta(library, 'flows', case.flow, rule)
            if (sink['safety'] == 'safe' and sink.get('decides', 'flow') == 'flow'
                    and meta(library, 'sources', case.source, rule)['controllable']
                    and flow['taint'] == 'preserves' and case.flow not in REWRITES
                    and not label(case, library, rule)):
                found[(case.flow, case.sink)] = case
    return list(found.values())


@pytest.mark.parametrize('case', preserving_safe_cases(),
                         ids=lambda case: f'{case.flow}-{case.sink}')
def test_attacks_come_out_of_the_flow_of_a_safe_case(case):
    """Otherwise the flow defeats them, and they say nothing about the sink."""
    library = load_components()
    sink = library.get('sinks', case.sink).meta
    padding = library.get('flows', case.flow).meta.get('probe_padding', '')
    category = load_categories()[sink['category']]
    intact = []
    checked = {**category['probe'], **sink.get('probe', {})}
    for attack in probe.attack_list(category, sink, checked):
        if isinstance(attack, str):
            try:
                out = str(after_flow(case, library, attack + padding))
            except ValueError:
                continue                    # the flow refuses it
            intact += [attack] if out in (attack, attack + padding) else []
    assert len(intact) >= 6 or (case.flow, case.sink) in FEW_SURVIVE, intact


def test_every_value_that_claims_to_be_an_attack_needs_a_witness():
    categories = load_categories()
    wanted = probe.attacks_to_witness(categories, probe.witness_library())
    listed = {(name, repr(value)) for name, check, value in wanted}
    assert ('xpathi', 'True') in listed
    assert ('cmdi', 'True') not in listed              # a shape
    assert all(sum(name == category for name, _, _ in wanted) >= 6 for category in categories)


def test_the_witnesses_are_unsafe_and_not_part_of_the_suite():
    library, suite = probe.witness_library(), load_components()
    extra = set(library.names('sinks')) - set(suite.names('sinks'))
    assert extra and all(name.startswith('witness_') and library.get('sinks', name).meta['safety']
                         == 'unsafe' for name in extra)


@pytest.mark.parametrize('name', ['path_open_write_alt', 'xpath_lxml_apostrophe_check',
                                  'xpath_elementpath_apostrophe_check', 'xpath_lxml_variables'])
def test_sinks_an_attack_gets_through_are_not_declared_safe(name):
    library = load_components()
    assert meta(library, 'sinks', name)['safety'] == 'safe'        # 0.1 is frozen
    assert meta(library, 'sinks', name, 'exploitability')['safety'] == 'unsafe'


def test_a_sink_observed_another_way_is_sent_the_shapes_too():
    category = {'probe': {'check': 'body'}, 'attacks': ['a'], 'shapes': [True, ['x']],
                'attacks_by_check': {'file_created': ['b']}}
    assert probe.attack_list(category, {}, {'check': 'file_created'}) == ['b', True, ['x']]


def test_the_case_number_is_filled_into_lists_and_objects():
    case = Case(number=7, group='g', source='s', flow='f', sink='k', page='p')
    assert probe.substituted(['a-{case}', {'k': 'b-{case}'}], case) == ['a-7', {'k': 'b-7'}]


@pytest.mark.parametrize('raises, reported', [([], True), (['KeyError'], False)])
def test_a_safe_sink_attacked_directly_must_declare_its_errors(raises, reported):
    library = load_components()
    library.add(Component(
        'sinks', 'fake', {'category': 'xss', 'safety': 'safe', 'raises': raises},
        '\t\tif {@ value @} == "boom":\n\t\t\traise KeyError("boom")\n\t\treturn "ok"\n'))
    library.names = lambda kind: ['fake']
    found = probe.broken_safe_sinks(library, CATEGORIES)
    assert bool(found) is reported
    assert all('fake' in line and 'KeyError' in line for line in found)


def test_no_attack_is_ever_sent_to_case_657():
    case = Case(number=657, group='g', source='s', flow='f', sink='k', page='p')
    with pytest.raises(probe.CannotSend, match='left out'):
        probe.attack_that_works(None, case, None, None, None, None, None, 'exploitability')


def test_dict_keys_are_filled_too():
    case = Case(number=7, group='g', source='s', flow='f', sink='k', page='p')
    assert probe.substituted({'a-{case}': 1}, case) == {'a-7': 1}


def test_a_pickle_payload_can_be_asked_for_in_several_encodings():
    case = Case(number=7, group='g', source='s', flow='f', sink='k', page='p')
    attacks = load_components().get('sinks', 'deser_pickle_loads').meta['attacks']
    values = [probe.substituted(attack, case) for attack in attacks]
    assert len(set(values)) == len(values) >= 6
    assert not any(value.startswith('@') or ' ' in value for value in values)


def test_every_deserialization_sink_says_what_it_reads():
    library = load_components()
    for name in library.names('sinks'):
        sink = library.get('sinks', name).meta
        if sink['category'] == 'deserialization':
            assert sink.get('kind') in ('pickle', 'yaml'), name


@pytest.mark.parametrize('name', ['xpath_lxml_apostrophe_check',
                                  'xpath_elementpath_apostrophe_check', 'xpath_lxml_variables'])
def test_a_corrected_xpath_sink_has_a_probe_that_is_not_text(name):
    sink = meta(load_components(), 'sinks', name, 'exploitability')
    assert not isinstance(sink['probe']['payload'], str)


def test_the_attack_loop_counts_what_arrives_and_what_cannot_be_sent():
    tally = {}
    library = Library()
    library.add(load_components().get('handlers', 'passthrough'))
    library.add(Component('sources', 's', {'controllable': True, 'send': 'header'},
                          '\t\tRESPONSE = ""\n\t\tparam = request.headers.get("{@ test @}", "")\n'))
    library.add(Component('flows', 'f', {'taint': 'preserves'}, '\t\tbar = param\n'))
    library.add(Component('sinks', 'k', {'category': 'xss', 'safety': 'safe'},
                          '\t\treturn "ok"\n'))
    categories = {'xss': {**CATEGORIES['xss'], 'attacks': ['one', 'two', 'two', 'a\nb', '\u02bc']}}
    probe.verify(probe.handler_app(CASE, library), CASE, library, categories, tally=tally)
    assert tally == {'delivered': 3, 'skipped': 2}            # '<b>', 'one', 'two'


def test_a_safe_case_with_few_variants_must_be_named():
    report = dict(cases=[], not_reached_by_crawler=[], fewer_than_six_variants=['X'])
    listed = dict(not_verifiable={}, not_reached_by_crawler={})
    assert probe.gate(report, listed) == 1
    assert probe.gate(report, {**listed, 'fewer_than_six_variants': {'X': 'why'}}) == 0
    assert probe.gate({**report, 'fewer_than_six_variants': []},
                      {**listed, 'fewer_than_six_variants': {'X': 'why'}}) == 1
