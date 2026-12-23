"""Outcomes of the verifier, checked against a tiny fake app."""
import dataclasses
import functools
import json
import re
import socket
import textwrap
import threading

import flask
import pytest
import yaml
from werkzeug.serving import make_server

from generator.build import load_categories, manifest_path
from generator.model import Case, Component, Library, label, load_components, load_manifest
from generator.render import _context, render_text
from verify import probe

CASE = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')
CATEGORIES = {'xss': {'probe': {
    'payload': '<b>', 'benign': 'hello', 'check': 'body', 'expect': '<b>'}}}


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """observe() writes to testfiles/, which must not be the repository's."""
    (tmp_path / 'testfiles').mkdir()
    monkeypatch.setattr(probe, 'REPO', tmp_path)


def run(answer, safety='safe', source=None, flow=None, function=None, **sink):
    """verify() for one case whose handler returns answer(value)."""
    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', methods=['GET', 'POST'],
                     view_func=lambda: answer(flask.request.form.get(CASE.name, '')),
                     endpoint='case')
    library = Library()
    library.add(Component('sources', 's', {'controllable': True, 'send': 'form', **(source or {})}, ''))
    library.add(Component('flows', 'f', {'taint': 'preserves', **(flow or {})}, ''))
    library.add(Component('sinks', 'k', {'category': 'xss', 'safety': safety, **sink}, ''))
    return (function or probe.verify)(app, CASE, library, CATEGORIES)


def test_vulnerable_case_is_confirmed_when_the_probe_works():
    assert run(lambda v: v, safety='unsafe') == ('confirmed', '')


def test_vulnerable_case_is_contradicted_when_the_probe_fails():
    assert run(lambda v: 'x', safety='unsafe')[0] == 'contradicted'


def test_safe_case_is_confirmed_when_only_the_harmless_value_works():
    assert run(lambda v: 'ok' if v == 'hello' else 'Failed',
               error_text='Failed') == ('confirmed', '')


def test_safe_case_is_contradicted_when_the_probe_works():
    assert run(lambda v: v)[0] == 'contradicted'


@pytest.mark.parametrize('status', [500, 404])
def test_failing_harmless_request_is_not_verifiable(status):
    assert run(lambda v: ('x', status)) == (
        'not verifiable', f'harmless request returns {status}')


@pytest.mark.parametrize('error_text', ['Failed', ['Other', 'Failed']])
def test_safe_case_is_not_confirmed_on_an_error_path(error_text):
    outcome, detail = run(lambda v: 'Failed to load', error_text=error_text)
    assert outcome == 'not verifiable'
    assert '"Failed"' in detail
    assert 'never reaches' not in detail


@pytest.mark.parametrize('parts', [
    {'flow': {'taint': 'drops'}}, {'source': {'controllable': False}}])
def test_reason_says_when_the_value_never_reaches_the_sink(parts):
    outcome, detail = run(lambda v: 'Failed to load', error_text='Failed', **parts)
    assert outcome == 'not verifiable'
    assert 'never reaches the sink' in detail


def test_harmless_value_gets_the_padding_its_flow_cuts_off():
    # Like superstring_slice: the last character is lost.
    answer = lambda v: 'ok' if v[:-1] in ('<b>', 'hello') else 'Failed'   # noqa: E731
    assert run(answer, flow={'probe_padding': '~'}, error_text='Failed') == ('confirmed', '')


def test_rejects_all_is_confirmed_when_the_harmless_value_is_rejected():
    assert run(lambda v: 'Invalid Path.', rejects_all=True,
               error_text='Invalid Path') == ('confirmed', '')


def test_rejects_all_is_contradicted_when_the_harmless_value_is_accepted():
    outcome, detail = run(lambda v: 'ok' if v == 'hello' else 'Invalid Path.',
                          rejects_all=True, error_text='Invalid Path')
    assert outcome == 'contradicted'
    assert 'reject' in detail


def test_rejects_all_does_not_hide_a_server_error():
    assert run(lambda v: ('Invalid Path.', 500), rejects_all=True, error_text='Invalid Path') == (
        'not verifiable', 'harmless request returns 500')


def test_rejects_all_does_not_hide_a_working_probe():
    assert run(lambda v: 'Invalid Path.' if v == 'hello' else v, rejects_all=True,
               error_text='Invalid Path')[0] == 'contradicted'


def test_safe_case_needs_the_success_text_its_sink_declares():
    # A branch that answers nothing has no error text to look for.
    outcome, detail = run(lambda v: '', success_text='exists')
    assert (outcome, detail) == (
        'not verifiable', 'harmless request does not produce the success text "exists"')
    assert run(lambda v: 'exists', success_text='exists') == ('confirmed', '')


COOKIE_CHECK = {'check': 'insecure_cookie'}


@pytest.mark.parametrize('safety', ['safe', 'unsafe'])
def test_cookie_check_needs_a_cookie(safety):
    assert run(lambda v: 'x', safety=safety, probe=COOKIE_CHECK) == (
        'not verifiable', 'no cookie was set')


@pytest.mark.parametrize('safety, flags', [('safe', '; Secure'), ('unsafe', '')])
def test_cookie_check_reads_the_secure_flag(safety, flags):
    def answer(value):
        return 'x', 200, {'Set-Cookie': f'SomeCookie=1{flags}'}
    assert run(answer, safety=safety, probe=COOKIE_CHECK) == ('confirmed', '')


def test_examine_lists_a_case_that_rejects_everything():
    assert run(lambda v: 'Invalid Path.', function=probe.examine, rejects_all=True,
               error_text='Invalid Path') == ('confirmed', '', True)
    assert run(lambda v: 'ok', function=probe.examine) == ('confirmed', '', False)


def test_failing_rejection_check_shows_in_the_outcome(monkeypatch):
    def broken(*args):
        raise RuntimeError('boom')
    monkeypatch.setattr(probe, 'rejects_harmless', broken)
    outcome, detail, rejects = run(lambda v: 'Invalid Path.', function=probe.examine,
                                   rejects_all=True, error_text='Invalid Path')
    assert (outcome, rejects) == ('not verifiable', False)
    assert 'RuntimeError: boom' in detail


def test_failing_rejection_check_does_not_hide_a_contradiction(monkeypatch):
    def broken(*args):
        raise RuntimeError('boom')
    monkeypatch.setattr(probe, 'rejects_harmless', broken)
    outcome, detail, _ = run(lambda v: v, function=probe.examine,
                             rejects_all=True, error_text='Invalid Path')
    assert outcome == 'contradicted'
    assert 'RuntimeError: boom' in detail


def test_a_flag_no_victim_request_can_carry_is_not_verifiable():
    def answer(value):
        return 'x', 200, {'Set-Cookie': 'SomeCookie=1; Secure'}
    parts = dict(source={'cross_site': False}, needs_cross_site=True, probe=COOKIE_CHECK)
    outcome = run(answer, function=lambda *a: probe.verify(*a, rule='exploitability'),
                  safety='unsafe', **parts)
    assert outcome == ('not verifiable', 'an attacker cannot send this in a victim request')
    # A source that ignores the flag is still checked.
    parts['source'] = {'cross_site': False, 'controllable': False}
    assert run(answer, function=lambda *a: probe.verify(*a, rule='exploitability'),
               safety='unsafe', **parts) == ('confirmed', '')


def secure_cookie(value):
    return 'x', 200, {'Set-Cookie': 'SomeCookie=1; Secure'}


@pytest.mark.parametrize('rule, parts', [
    ('pattern', {}),                                        # the condition is not in force
    ('exploitability', {'flow': {'taint': 'drops'}}),       # safe for another reason
    ('exploitability', {'safety': 'safe'}),
    ('exploitability', {'needs': ['case'],
                        'source': {'cross_site': False, 'cannot_carry': ['case']}}),
])
def test_the_victim_request_reason_needs_the_cross_site_condition(rule, parts):
    parts = {'safety': 'unsafe', 'source': {'cross_site': False}, **parts}
    _, detail = run(secure_cookie, function=lambda *a: probe.verify(*a, rule=rule),
                    needs_cross_site=True, probe=COOKIE_CHECK, **parts)
    assert 'victim request' not in detail


def test_the_verifier_reads_the_sink_through_the_labelling_rule():
    def answer(value):
        return 'Invalid Path.'
    override = dict(rejects_all=True, error_text='Invalid Path')
    assert run(answer, function=lambda *a: probe.examine(*a, rule='exploitability'),
               exploitability=override) == ('confirmed', '', True)
    assert run(answer, function=probe.examine, exploitability=override)[2] is False

    override = dict(probe={'payload': 'other', 'expect': 'found'})
    assert run(lambda v: 'found' if v == 'other' else 'x', safety='unsafe',
               function=lambda *a: probe.verify(*a, rule='exploitability'),
               exploitability=override) == ('confirmed', '')

    assert run(secure_cookie, function=lambda *a: probe.verify(*a, rule='exploitability'),
               safety='unsafe', source={'cross_site': False}, probe=COOKIE_CHECK,
               exploitability={'needs_cross_site': True})[1] == (
        'an attacker cannot send this in a victim request')


def served_header_names(name):
    """Header names a handler sees when name is sent to the shipped server."""
    app = flask.Flask(__name__)
    app.add_url_rule('/', view_func=lambda: list(flask.request.headers.keys()))
    server = make_server('127.0.0.1', 0, app)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        with socket.create_connection(('127.0.0.1', server.server_port), timeout=10) as client:
            client.sendall(f'GET / HTTP/1.0\r\n{name}: x\r\n\r\n'.encode())
            answer = b''.join(iter(lambda: client.recv(4096), b''))
    finally:
        server.shutdown()
        thread.join()
        server.server_close()
    return json.loads(answer.split(b'\r\n\r\n', 1)[1])


@pytest.mark.parametrize('name', ['../xxe.txt', '//evil.example', 'plain-name'])
def test_the_verifier_sends_header_names_the_server_accepts(name):
    assert name.title() in served_header_names(name)
    assert probe.request_for(CASE, {'send': 'header_name'}, name)['headers'] == {name: CASE.name}


@pytest.mark.parametrize('name', ['https://evil.example', 'under_score', 'two words'])
def test_the_verifier_refuses_header_names_the_server_changes(name):
    assert name.title() not in served_header_names(name)
    with pytest.raises(probe.CannotSend):
        probe.request_for(CASE, {'send': 'header_name'}, name)


def test_a_source_probe_applies_to_that_source_only():
    library, categories = load_components(), load_categories()
    _, cases = load_manifest(manifest_path('extended'))
    payloads = {case.number: probe.prepare(case, library, categories)[3] for case in cases}
    assert payloads[610] == '../xxe.txt'
    assert payloads[620] == '../probe-620'            # set by the sink
    assert payloads[1] == '../helpers/resources/xxe.txt'


def after_flow(case, library, value):
    """The value the sink receives, computed by running the case's flow."""
    names = {'param': value}
    flow = library.get('flows', case.flow)
    helper = library.get('helpers', flow.meta['helper']) if 'helper' in flow.meta else None
    if helper and not helper.meta.get('module'):
        exec(render_text(helper.body, _context(case, library)), names)
    exec(textwrap.dedent(render_text(flow.body, _context(case, library))), names)
    return names.get('bar', value)


def safe_yaml_cases():
    """Safe YAML cases whose client value reaches the sink and can be sent."""
    library = load_components()
    _, cases = load_manifest(manifest_path('extended'))
    for case in cases:
        source = library.get('sources', case.source).meta
        if (case.sink.startswith('deser_yaml') and not label(case, library)
                and source['controllable'] and source['send'] != 'header_name'
                and library.get('flows', case.flow).meta['taint'] == 'preserves'):
            yield case


@pytest.mark.parametrize('case', safe_yaml_cases(), ids=lambda case: case.name)
def test_yaml_attack_survives_the_flow_of_a_safe_case(case):
    """Otherwise the probe fails because of the flow, not because of safe_load.

    The payload only reads an environment variable that is not set.
    """
    library = load_components()
    *_, payload = probe.prepare(case, library, load_categories())
    value = str(after_flow(case, library, payload))
    assert yaml.load(value, Loader=yaml.Loader)['text'] == 'PROBE42'
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(value)


def test_yaml_attack_is_checked_for_the_listed_cases():
    assert [case.number for case in safe_yaml_cases()] == [79, 80, 271, 434, 435, 828, 904, 998, 1312, 1344,
                                                              1381, 1402, 1423, 1444, 1733]


def sinks():
    library = load_components()
    return [library.get('sinks', name) for name in library.names('sinks')]


def test_every_sink_with_an_error_branch_declares_its_text():
    missing = [s.name for s in sinks()
               if ('except' in s.body or s.meta.get('rejects_all'))
               and not s.meta.get('error_text')]
    assert missing == []


def test_every_declared_error_text_occurs_in_its_sink():
    wrong = [(s.name, text) for s in sinks() for text in probe.error_texts(s.meta)
             if text not in s.body]
    assert wrong == []


def test_a_silent_error_branch_requires_a_success_text():
    silent = [s for s in sinks() if re.search(r'except \w+:\n\s+pass\n', s.body)]
    assert [s.name for s in silent] == ['path_file_uri_open']
    assert all(s.meta.get('success_text', '<missing>') in s.body for s in silent)


def test_only_the_contained_path_sinks_claim_to_reject_everything():
    assert [s.name for s in sinks() if s.meta.get('rejects_all')] == [
        'path_pathlib_exists_contained', 'path_pathlib_read_contained']


def test_probe_fields_are_known():
    known = {'payload', 'benign', 'check', 'expect'}
    assert all(set(s.meta.get('probe', {})) <= known for s in sinks())
    assert all(set(c['probe']) <= known for c in load_categories().values())


# A safe case whose sink fails: what reaches the sink is observed instead.

def observed(flow_body, taint='drops', source=None, source_body=None, value_name='param',
             sink_body='\t\tif {@ value @}: return "Failed"\n', padding=None):
    """verify() for a case whose sink always fails, with a source and flow that run."""
    source_body = source_body or (
        '\t\tRESPONSE = ""\n'
        '\t\tparam = request.form.get("{@ test @}", "")\n')
    library = Library()
    library.add(load_components().get('handlers', 'passthrough'))
    library.add(Component('sources', 's', {'controllable': True, 'send': 'form', **(source or {})},
                          source_body))
    direct = {'direct': True} if value_name == 'param' and not flow_body else {}
    if padding:
        direct['probe_padding'] = padding
    library.add(Component('flows', 'f', {'taint': taint, **direct}, flow_body))
    library.add(Component('sinks', 'k', {'category': 'xss', 'safety': 'safe', 'error_text': 'Failed'},
                          sink_body))
    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', methods=['GET', 'POST'],
                     view_func=lambda: 'Failed', endpoint='case')
    return probe.verify(app, CASE, library, CATEGORIES)


@pytest.mark.parametrize('flow', [
    '\t\tbar = "bob"\n',
    '\t\tbar = "safe!" if param else "safe!"\n',
])
def test_a_dropped_value_is_confirmed_and_reported(flow):
    outcome, detail = observed(flow)
    assert outcome == 'confirmed'
    assert detail.endswith(f'the sink receives {"bob" if "bob" in flow else "safe!"!r} '
                           'for all three values sent (attack, harmless, random)')


def test_a_value_dropped_by_the_source_is_confirmed():
    body = '\t\tRESPONSE = ""\n\t\tbar = "12345"\n'
    outcome, detail = observed('', taint='preserves', source={'controllable': False},
                               source_body=body, value_name='bar')
    assert outcome == 'confirmed'
    assert "'12345'" in detail


DEPENDS = 'what the sink receives depends on the client value'
CONTAINS = 'what the sink receives contains the attack'


@pytest.mark.parametrize('flow, reason', [
    ('\t\tbar = param\n', DEPENDS),                                  # passes it through
    ('\t\timport html\n\t\tbar = html.escape(param)\n', DEPENDS),     # transforms it
    ('\t\tbar = param.upper()\n', DEPENDS),
    ('\t\tbar = str(len(param))\n', DEPENDS),                          # derived from it
    ('\t\tbar = "bob" if param == "<b>" else param\n', DEPENDS),       # drops only the payload
    ('\t\tbar = "bob" if param in ("<b>", "hello") else param\n', DEPENDS),
    ('\t\tbar = "constant <B> text"\n', CONTAINS),
    ('\t\tbar = b"constant <b> text"\n', CONTAINS),
    ('\t\tbar = len(param) * 0\n', 'the sink receives a value of type int, not text'),
])
def test_a_value_that_is_not_shown_to_be_dropped_is_not_confirmed(flow, reason):
    outcome, detail = observed(flow)
    assert outcome == 'not verifiable'
    assert detail.endswith(f'(not observed: {reason})')


def test_the_attack_is_found_without_the_padding_its_flow_cuts_off():
    # The payload sent is '<b>~'; what is left of it after such a flow is '<b>'.
    outcome, detail = observed('\t\tbar = "<b>"\n', padding='~')
    assert outcome == 'not verifiable'
    assert detail.endswith(f'(not observed: {CONTAINS})')


@pytest.mark.parametrize('body', [
    '\t\tif {@ value @} == "bob": return "Failed"\n\t\treturn param\n',
    '\t\treturn {@ value @} + request.form.get("x", "")\n',
    '\t\timport flask\n\t\treturn {@ value @} + flask.session["x"]\n',
    '\t\treturn "Failed"\n',                                      # does not say what it reads
])
def test_a_sink_that_may_read_the_client_value_elsewhere_is_not_confirmed(body):
    outcome, detail = observed('\t\tbar = "bob"\n', sink_body=body)
    assert outcome == 'not verifiable'
    assert 'the sink may read client data other than through its value' in detail


def test_a_sink_may_not_name_bar_beside_its_value():
    # With the direct flow the value is param, so bar is another variable.
    body = '\t\tRESPONSE = ""\n\t\tparam = request.form.get("{@ test @}", "")\n\t\tbar = param\n'
    outcome, detail = observed('', taint='preserves', source={'controllable': False},
                               source_body=body, sink_body='\t\treturn {@ value @} or bar\n')
    assert outcome == 'not verifiable'
    assert 'the sink may read client data' in detail


def test_the_direct_flow_is_observed_on_the_source_variable():
    outcome, detail = observed('')
    assert outcome == 'not verifiable'
    assert 'depends on' in detail


@pytest.mark.parametrize('flow, reason', [
    ('\t\tif param != "<b>":\n\t\t\traise ValueError\n\t\tbar = "bob"\n', '500'),
    ('\t\tif param != "<b>":\n\t\t\treturn "early"\n\t\tbar = "bob"\n', 'not reached'),
])
def test_a_flow_that_cannot_be_observed_is_not_verifiable(flow, reason):
    outcome, detail = observed(flow)
    assert outcome == 'not verifiable'
    assert reason in detail


def test_a_source_that_does_not_deliver_the_value_is_not_verifiable():
    body = '\t\tRESPONSE = ""\n\t\tparam = request.form.get("wrong name", "")\n'
    outcome, detail = observed('\t\tbar = "bob"\n', source_body=body)
    assert outcome == 'not verifiable'
    assert 'did not receive' in detail


def test_a_flow_said_to_keep_the_value_is_not_confirmed():
    assert observed('\t\tbar = "bob"\n', taint='preserves')[0] == 'not verifiable'


# The 68 cases listed in the audit (safe, and the sink fails on what it gets).
DROPPED = {                 # what reaches the sink: case numbers
    '12345': [1252, 1254, 1256, 1258, 1260],
    'SomeOKString': [81, 509, 999, 1099],
    'This_should_always_happen': [156, 264, 344, 513, 514, 815, 902, 995, 997],
    'a-Value': [345, 347, 349, 461, 538, 996, 1024],
    'a_Value': [206, 291, 346, 602, 759, 850, 901, 987, 1100, 1160],
    'bar': [1122, 1159, 1166, 1167, 1172, 1174, 1230],
    'benchmark': [1025, 1091, 1096, 1101, 1102, 1228],
    'bob': [157, 162, 263, 420, 508, 540, 600, 608, 851, 988, 1165],
    'moresafe': [423, 424, 459, 603, 609, 679, 826, 893, 903],
}


@functools.cache
def real_suite():
    return load_components(), load_categories(), load_manifest(manifest_path('extended'))[1]


def observe_real(number, **change):
    library, categories, cases = real_suite()
    case = next(c for c in cases if c.number == number)
    case = dataclasses.replace(case, **change)
    sink, source, settings, payload = probe.prepare(case, library, categories, 'exploitability')
    return source, probe.sink_input(case, library, source, settings, payload, 'exploitability')


@pytest.mark.parametrize('number, expected', sorted(
    (number, value) for value, numbers in DROPPED.items() for number in numbers))
def test_the_listed_cases_drop_the_client_value(number, expected):
    source, value = observe_real(number)
    assert value == expected
    if source['controllable']:
        # The same delivery with a flow that keeps the value must be noticed.
        with pytest.raises(probe.NotObserved, match='depends on'):
            observe_real(number, flow='assign')


def gate_report(contradicted=(), not_verifiable=(), not_reached=()):
    cases = [dict(case=name, outcome=outcome, detail='') for outcome, names in
             (('contradicted', contradicted), ('not verifiable', not_verifiable))
             for name in names]
    return {'cases': cases, 'not_reached_by_crawler': list(not_reached)}


EXPECTED = {'not_verifiable': {'A': 'reason'}, 'not_reached_by_crawler': {'B': 'reason'}}
AS_EXPECTED = dict(not_verifiable=['A'], not_reached=['B'])


def test_gate_passes_when_the_sets_match(capsys):
    assert probe.gate(gate_report(**AS_EXPECTED), EXPECTED) == 0
    assert capsys.readouterr().out == ''


@pytest.mark.parametrize('change, problem', [
    ({'not_verifiable': ['A', 'C']}, 'C is not verifiable but not listed'),
    ({'not_verifiable': []}, 'A is listed as not_verifiable, which it no longer is'),
    ({'not_reached': ['B', 'C']}, 'C is not reached by the crawler but not listed'),
    ({'not_reached': []}, 'B is listed as not_reached_by_crawler, which it no longer is'),
    ({'contradicted': ['C']}, 'C is contradicted'),
])
def test_gate_fails_on_any_difference(change, problem, capsys):
    assert probe.gate(gate_report(**{**AS_EXPECTED, **change}), EXPECTED) == 1
    assert problem in capsys.readouterr().out


def test_gate_accepts_an_empty_section():
    empty = {'not_verifiable': None, 'not_reached_by_crawler': None}
    assert probe.gate(gate_report(), empty) == 0


def test_the_expected_outcomes_name_cases_and_give_reasons():
    expected = probe.load_expected()
    others = {name: expected.pop(name) for name in ('experimental', 'fastapi')}
    for name, sections in {'extended': expected, **others}.items():
        names = {case.name for case in load_manifest(manifest_path(name))[1]}
        http = sections.pop('http')
        # For verify/crawl.sh; its reasons are one comment for the whole list.
        unwritten = sections.pop('not_written_by_crawler')
        assert set(unwritten) <= names and len(set(unwritten)) == len(unwritten)
        assert set(sections) == {'not_verifiable', 'not_reached_by_crawler'}
        for section in sections.values():
            assert set(section) <= names
            assert all(reason.strip() for reason in section.values())
        assert set(http) <= names
        for entry in http.values():
            assert set(entry['differs']) <= set(probe.COMPARED) and entry['differs']
            assert entry['reason'].strip()


@pytest.mark.parametrize('failing', ['extended', 'experimental', 'fastapi', None])
def test_the_run_fails_if_any_suite_fails_its_gate(monkeypatch, tmp_path, failing):
    ran = []

    def fake(app, name, report_path, expected):
        ran.append((name, report_path.name, sorted(expected)[:1]))
        return int(name == failing)

    monkeypatch.setattr(probe, 'run_suite', fake)
    # These run exploits, which belong in the container.
    monkeypatch.setattr(probe, 'without_witness', lambda *a: [])
    monkeypatch.setattr(probe, 'broken_safe_sinks', lambda *a: [])
    monkeypatch.setattr('sys.argv', ['probe.py', '--report', str(tmp_path / 'out.json')])
    monkeypatch.chdir(probe.EXPECTED.parent.parent)     # the app is imported from here

    assert probe.main() == int(failing is not None)
    assert [name for name, _, _ in ran] == ['extended', 'experimental', 'fastapi']
    assert [path for _, path, _ in ran] == ['out.json', 'out-experimental.json',
                                            'out-fastapi.json']


def test_attacks_name_the_repository_and_the_case():
    """A file attack that still says @root would fail for the wrong reason."""
    wanted = f'{probe.REPO}/1'
    outcome, detail = run(lambda v: '<b>' if v == wanted else 'ok', attacks=['@root/{case}'])
    assert outcome == 'contradicted', detail


@pytest.mark.parametrize('gate, key', [
    ('without_witness', 'attacks_without_witness'),
    ('broken_safe_sinks', 'safe_sinks_an_attack_gets_through')])
def test_the_run_fails_and_says_so_if_an_attack_gate_does(monkeypatch, tmp_path, gate, key):
    monkeypatch.setattr(probe, 'run_suite', lambda *a: 0)
    monkeypatch.setattr(probe, 'without_witness', lambda *a: [])
    monkeypatch.setattr(probe, 'broken_safe_sinks', lambda *a: [])
    monkeypatch.setattr(probe, gate, lambda *a: ['something'])
    monkeypatch.setattr('sys.argv', ['probe.py', '--report', str(tmp_path / 'out.json')])
    monkeypatch.chdir(probe.EXPECTED.parent.parent)     # the app is imported from here

    assert probe.main() == 1
    assert json.loads((tmp_path / 'out.json').read_text())[key] == ['something']


def test_with_http_each_suite_is_compared_with_its_first_report(monkeypatch, tmp_path):
    ran = []

    def fake(app, name, report_path, expected, first):
        ran.append((name, report_path.name, first.name))
        return int(name == 'experimental')

    monkeypatch.setattr(probe, 'run_suite', fake)
    monkeypatch.setattr('sys.argv', ['probe.py', '--http', '--report', str(tmp_path / 'out.json')])
    monkeypatch.chdir(probe.EXPECTED.parent.parent)     # the app is imported from here

    assert probe.main() == 1
    assert ran == [('extended', 'out-http.json', 'out.json'),
                   ('experimental', 'out-http-experimental.json', 'out-experimental.json'),
                   ('fastapi', 'out-http-fastapi.json', 'out-fastapi.json')]
    assert probe.TRANSPORT is None


@pytest.mark.parametrize('name', ['choice', 'choices'])
def test_a_value_drawn_from_random_is_noticed_whatever_draws_it(name):
    def answer(value):
        import random
        assert getattr(random, name)('ab', **({'k': 2} if name == 'choices' else {}))
        return 'ok'

    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', 'case', lambda: answer(''),
                     methods=['POST'])
    hit, _, _ = probe.observe(app, CASE, {'send': 'form'}, 'x', {}, 'weak_random')
    assert hit
