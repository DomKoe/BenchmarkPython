"""Outcomes of the verifier, checked against a tiny fake app."""
import flask
import pytest

from generator.build import load_categories
from generator.model import Case, Component, Library, load_components
from verify import probe

CASE = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')
CATEGORIES = {'xss': {'probe': {
    'payload': '<b>', 'benign': 'hello', 'check': 'body', 'expect': '<b>'}}}


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """observe() writes to testfiles/, which must not be the repository's."""
    (tmp_path / 'testfiles').mkdir()
    monkeypatch.setattr(probe, 'REPO', tmp_path)


def run(answer, safety='safe', source=None, flow=None, **sink):
    """verify() for one case whose handler returns answer(value)."""
    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', methods=['GET', 'POST'],
                     view_func=lambda: answer(flask.request.form.get(CASE.name, '')),
                     endpoint='case')
    library = Library()
    library.add(Component('sources', 's', {'controllable': True, 'send': 'form', **(source or {})}, ''))
    library.add(Component('flows', 'f', {'taint': 'preserves', **(flow or {})}, ''))
    library.add(Component('sinks', 'k', {'category': 'xss', 'safety': safety, **sink}, ''))
    return probe.verify(app, CASE, library, CATEGORIES)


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


def test_only_the_contained_path_sinks_claim_to_reject_everything():
    assert [s.name for s in sinks() if s.meta.get('rejects_all')] == [
        'path_pathlib_exists_contained', 'path_pathlib_read_contained']


def test_probe_fields_are_known():
    known = {'payload', 'benign', 'check', 'expect'}
    assert all(set(s.meta.get('probe', {})) <= known for s in sinks())
    assert all(set(c['probe']) <= known for c in load_categories().values())
