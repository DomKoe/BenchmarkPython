"""The verifier's HTTP mode, checked against tiny fake apps on loopback."""
import io
import json

import flask
import pytest
from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse

from generator.model import Case, Component, Library
from verify import asgi, probe, served
from verify.asgi import CannotSend


@pytest.fixture(autouse=True)
def workspace(tmp_path, monkeypatch):
    """observe() writes files, which must not land in the repository."""
    (tmp_path / 'testfiles').mkdir()
    monkeypatch.setattr(probe, 'REPO', tmp_path)


@pytest.fixture
def transport():
    with served.Transport() as transport:
        yield transport


def echo_app():
    """A Flask app that answers with what its handler received."""
    app = flask.Flask(__name__)
    app.secret_key = b'for this test'
    app.seen = []

    @app.route('/', methods=['GET', 'POST'])
    @app.route('/<path:path>', methods=['GET', 'POST'])
    def echo(path=''):
        request = flask.request
        app.seen.append(path)
        return flask.jsonify(
            headers=list(request.headers.items()), args=request.args.to_dict(),
            form=request.form.to_dict(), cookies=request.cookies.to_dict(),
            files={name: file.read().decode() for name, file in request.files.items()},
            json=request.get_json(silent=True),
            body=request.get_data(as_text=True))

    @app.route('/boom')
    def boom():
        raise RuntimeError('boom')

    @app.route('/session')
    def session():
        flask.session['key'] = 'value'
        return 'x'

    @app.route('/two-cookies')
    def cookies():
        response = flask.make_response('x')
        response.set_cookie('a', '1', secure=True)
        response.set_cookie('b', '2')
        return response

    @app.route('/redirect')
    def redirect():
        return flask.redirect('//evil.example')

    return app


def received(transport, **request):
    response = transport.client(echo_app()).open('/', **request)
    assert response.status_code == 200
    return json.loads(response.get_data(as_text=True))


def test_only_common_headers_are_added_to_the_case_s_own(transport):
    import helpers.utils
    names = [name for name, _ in received(
        transport, method='POST', data={'a': '1'}, headers={'zz-own': 'v'})['headers']]
    assert [n for n in names if n.lower() not in helpers.utils.commonHeaderNames] == ['Zz-Own']


def test_the_server_decides_the_case_of_a_header_name(transport):
    got = dict(received(transport, headers={'../xxe.txt': 'v'})['headers'])
    assert got['../Xxe.Txt'] == 'v'


@pytest.mark.parametrize('name', [
    'under_score',                  # dropped by the server
    'two words',                    # ends the headers
    'https://evil.example',         # split at the colon
    ''])
def test_a_header_name_the_server_does_not_hand_on_counts_as_not_sent(transport, name):
    response = transport.client(echo_app()).open('/', headers={name: 'v'})
    assert 'header' in response.undelivered


def test_a_header_name_the_server_does_hand_on_is_delivered(transport):
    got = dict(received(transport, headers={'a"b(c)': 'v'})['headers'])
    assert got['A"B(C)'] == 'v'
    assert transport.client(echo_app()).open('/', headers={'fine': 'v'}).undelivered is None


@pytest.mark.parametrize('headers', [{'a': 'x\r\nb: y'}, {'a\nb': 'x'}, {'a': '\u0100'}])
def test_a_header_that_would_change_the_request_is_not_sent(transport, headers):
    app = echo_app()
    with pytest.raises(CannotSend):
        transport.client(app).open('/', headers=headers)
    assert app.seen == []


def test_cookies_are_sent_as_written(transport):
    client = transport.client(echo_app())
    client.set_cookie('name', 'a+b%20c')
    client.set_cookie('other', 'x y')
    got = json.loads(client.open('/').get_data(as_text=True))
    assert dict(got['headers'])['Cookie'] == 'name=a+b%20c; other=x y'
    # Werkzeug skips an unquoted value with a space; probes send cookies encoded.
    assert got['cookies'] == {'name': 'a+b%20c'}


@pytest.mark.parametrize('request_, field, expected', [
    (dict(method='POST', data={'n': 'a&b=c \u00e9'}), 'form', {'n': 'a&b=c \u00e9'}),
    (dict(method='GET', query_string='n=a%26b'), 'args', {'n': 'a&b'}),
    (dict(method='POST', json={'n': ['x', True]}), 'json', {'n': ['x', True]}),
    (dict(method='POST', data=b'raw', content_type='application/octet-stream'), 'body', 'raw'),
    (dict(method='POST', headers={'Content-Type': 'application/json'}, data=b'{"n":"v"}'),
     'json', {'n': 'v'}),
])
def test_bodies_and_queries_arrive(transport, request_, field, expected):
    assert received(transport, **request_)[field] == expected


def test_an_upload_arrives_as_a_file(transport):
    got = received(transport, method='POST', content_type='multipart/form-data',
                   data={'n': (io.BytesIO(b'a\r\nb'), 'value.txt')})
    assert got['files'] == {'n': 'a\r\nb'}


def test_status_headers_and_cookies_of_the_answer(transport):
    client = transport.client(echo_app())
    response = client.open('/redirect')
    assert (response.status_code, response.headers.get('location')) == (302, '//evil.example')
    cookies = transport.client(echo_app()).open('/two-cookies').headers.getlist('Set-Cookie')
    assert [c.split(';')[0] for c in cookies] == ['a=1', 'b=2']


def test_the_session_is_read_from_the_cookie_the_server_set(transport):
    client = transport.client(echo_app())
    with client.session_transaction() as session:
        assert session == {}
    client.open('/session')
    with client.session_transaction() as session:
        assert session == {'key': 'value'}


def test_an_exception_of_a_flask_handler_is_collected(transport, monkeypatch):
    monkeypatch.setattr(probe, 'TRANSPORT', transport)
    errors = []
    with probe._collecting(errors):
        response = probe.client_for(echo_app()).open('/boom')
    assert response.status_code == 500
    assert errors == ['RuntimeError: boom']


def fast_app():
    app = FastAPI(openapi_url=None)

    @app.get('/item/{value}', response_class=PlainTextResponse)
    def item(value: str):
        return value

    @app.get('/headers')
    def headers(request: Request):
        return list(request.headers.items())

    @app.get('/boom')
    def boom():
        raise RuntimeError('boom')

    return asgi.App(app)


def test_a_path_value_is_encoded_once_and_the_server_decides(transport):
    client = transport.client(fast_app())
    response = client.open('/item', path_value='a b%41?#')
    assert response.get_data(as_text=True) == 'a b%41?#'


@pytest.mark.parametrize('value', ['a\nb', 'a\n'])
def test_a_path_value_no_route_receives_counts_as_not_sent(transport, value):
    app = FastAPI(openapi_url=None)

    @app.get('/item/{value:path}', response_class=PlainTextResponse)
    def item(value: str):
        return value

    missed = transport.client(asgi.App(app)).open('/item', path_value=value)
    assert 'path' in missed.undelivered
    found = transport.client(asgi.App(app)).open('/item', path_value='a/../b')
    assert found.get_data(as_text=True) == 'a/../b'


# What each test client is allowed to refuse is what the server does not hand on.
# Control characters and blanks inside, at the start and at the end of a value.
ODD = [chr(code) for code in (*range(32), 127, 128, 133, 160)]
VALUES = [f'{a}{c}{b}' for c in ODD for a, b in (('a', 'b'), ('', 'a'), ('a', ''))] + [
    '\u2019', ' a ', '\ta\t', ' \x0ca', 'a\x0c ']


def header_app():
    app = FastAPI(openapi_url=None)

    @app.get('/')
    def header(request: Request):
        return [request.headers.get('zz')]

    return asgi.App(app)


def over_http(transport, app, value):
    """What the handler reads of the header, or None if it cannot be sent."""
    try:
        answer = transport.client(app).open('/', headers={'zz': value}).get_data(as_text=True)
    except CannotSend:
        return None
    body = json.loads(answer)
    return body[0] if isinstance(body, list) else dict(body['headers']).get('Zz')


def modelled(model, value):
    try:
        return model(value)
    except CannotSend:
        return None


@pytest.mark.parametrize('value', VALUES, ids=repr)
def test_the_flask_header_model_is_what_werkzeug_does(transport, value):
    assert modelled(probe.header_value, value) == over_http(transport, echo_app(), value)


@pytest.mark.parametrize('value', VALUES, ids=repr)
def test_the_fastapi_header_model_is_what_uvicorn_does(transport, value):
    def model(value):
        return asgi._header(value).decode('latin-1')
    assert modelled(model, value) == over_http(transport, header_app(), value)


# A request the server changed still runs the handler, and may still succeed.

def mangled(transport, monkeypatch, answer, value, check='body'):
    """observe() for a header name the server does not hand on."""
    monkeypatch.setattr(probe, 'TRANSPORT', transport)
    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', 'case', answer, methods=['POST'])
    case = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')
    errors = []
    return probe.observe(app, case, {'send': 'header_name'}, value,
                         {'expect': 'SUCCESS'}, check, errors=errors)


def when_the_header_is_absent():
    return 'SUCCESS' if 'Two Words' not in flask.request.headers else 'no'


def test_a_success_of_a_changed_request_counts(transport, monkeypatch):
    assert mangled(transport, monkeypatch, when_the_header_is_absent, 'two words')[0] is True


@pytest.mark.parametrize('answer, check', [
    (lambda: 'no', 'body'), (when_the_header_is_absent, None),
    (lambda: 'x', 'insecure_cookie')])         # the check itself has nothing to read
def test_a_changed_request_without_success_counts_as_not_sent(
        transport, monkeypatch, answer, check):
    monkeypatch.setattr(probe, 'TRACE', [])
    with pytest.raises(served.NotDelivered):
        mangled(transport, monkeypatch, answer, 'two words', check)
    assert probe.TRACE == []


def judged(monkeypatch, transport, answer):
    """attack_that_works() over HTTP with one attack the server does not hand on."""
    monkeypatch.setattr(probe, 'TRANSPORT', transport)
    app = flask.Flask(__name__)
    app.add_url_rule('/benchmark/xss-00/BenchmarkTest00001', 'case', answer, methods=['POST'])
    case = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')
    monkeypatch.setattr(probe, 'prepare', lambda *a: (None, None, None, 'first'))
    monkeypatch.setattr(probe, 'attack_list', lambda *a: ['two words'])
    monkeypatch.setattr(probe, 'meta', lambda *a: {})
    tally = {}
    found = probe.attack_that_works(
        app, case, None, {'xss': {}}, {'send': 'header_name'}, {'category': 'xss'},
        {'check': 'body', 'expect': 'SUCCESS'}, 'pattern', tally)
    return found, tally


def test_an_attack_that_works_only_because_the_server_changed_it_is_found(
        transport, monkeypatch):
    def answer():
        return 'SUCCESS' if 'Two Words' not in flask.request.headers and (
            'First' not in flask.request.headers) else 'no'
    assert judged(monkeypatch, transport, answer)[0] == ('two words', [])


def test_an_attack_that_did_not_arrive_is_skipped_even_if_its_request_failed(
        transport, monkeypatch):
    def answer():
        if 'First' not in flask.request.headers:
            raise KeyError('from the request the server changed')
        return 'no'
    assert judged(monkeypatch, transport, answer) == ((None, []), {'delivered': 1, 'skipped': 1})


def test_an_exception_of_a_fastapi_handler_is_reported_with_its_text(transport):
    response = transport.client(fast_app()).open('/boom')
    assert (response.status_code, response.error) == (500, 'RuntimeError: boom')
    after = transport.client(fast_app()).open('/item/x')
    assert (after.status_code, after.error) == (200, None)


@pytest.mark.parametrize('make, path, headers', [
    (echo_app, '/' + 'x' * 70000, {}),              # longer than werkzeug reads
    (fast_app, '/headers', {'two words': 'x'})])    # not a header name to h11
def test_a_request_the_server_refuses_cannot_be_sent(transport, make, path, headers):
    with pytest.raises(CannotSend, match='refused'):
        transport.client(make()).open(path, headers=headers)


@pytest.mark.filterwarnings('ignore::pytest.PytestUnhandledThreadExceptionWarning')
def test_a_connection_without_an_answer_is_an_error_not_an_answer(transport):
    def silent(environ, start_response):
        raise SystemExit                        # ends the server's thread for this request

    with pytest.raises((OSError, served.NoAnswer)):
        transport.client(silent).open('/')


def test_the_case_left_out_is_sent_nothing(transport):
    app = echo_app()
    with pytest.raises(CannotSend, match='left out'):
        transport.client(app).open(f'/benchmark/deserialization-00/{served.LEFT_OUT}')
    assert app.seen == []


def test_the_left_out_case_is_the_one_the_attacks_skip():
    assert served.LEFT_OUT == f'BenchmarkTest{probe.LEFT_OUT:05d}'


def test_the_suite_over_http_records_the_case_as_not_probed(transport, monkeypatch, tmp_path):
    case = Case(number=probe.LEFT_OUT, group='deserialization-00', source='s', flow='f',
                sink='k', page='p')
    library = Library()
    library.add(Component('sources', 's', {'controllable': True, 'send': 'form'}, ''))
    library.add(Component('flows', 'f', {'taint': 'preserves'}, ''))
    library.add(Component('sinks', 'k', {'category': 'deserialization', 'safety': 'unsafe'}, ''))
    monkeypatch.setattr(probe, 'TRANSPORT', transport)
    monkeypatch.setattr(probe, 'load_components', lambda: library)
    monkeypatch.setattr(probe, 'load_categories', lambda: {})
    monkeypatch.setattr(probe, 'load_manifest', lambda path: ({}, [case]))
    monkeypatch.setattr(probe, 'layout', lambda release: {'crawler': ''})
    monkeypatch.setattr(probe, 'crawler_entries', lambda path: {})

    def forbidden(*args, **kwargs):
        raise AssertionError('the case left out reached the prober')
    monkeypatch.setattr(probe, 'examine', forbidden)
    monkeypatch.setattr(probe, 'observe', forbidden)
    first = tmp_path / 'first.json'
    first.write_text(json.dumps({'cases': [dict(case=case.name, outcome='not verifiable')]}))

    app = echo_app()
    # The gate fails: with that case left out, nothing was probed.
    assert probe.run_suite(app, 'extended', tmp_path / 'out.json', {}, first) == 1
    report = json.loads((tmp_path / 'out.json').read_text())
    assert report['not_probed'] == [case.name]
    assert report['cases'] == []
    assert app.seen == []


def result(name, **change):
    return dict(case=name, outcome='confirmed', delivered=7, skipped=0,
                requests=[[200, False]], **change)


def report(*cases, **extra):
    return {'cases': list(cases), 'not_probed': [], 'fewer_than_six_variants': [], **extra}


def test_equal_reports_pass(capsys):
    first = report(result('A'), result('B'))
    assert probe.http_gate(first, first, {}) == 0
    assert capsys.readouterr().out == ''


@pytest.mark.parametrize('field, value', [
    ('outcome', 'not verifiable'), ('crawler', False), ('delivered', 6), ('skipped', 1),
    ('requests', [[404, False]])])
def test_an_unlisted_difference_fails(field, value, capsys):
    changed = {**result('A'), field: value}
    assert probe.http_gate(report(result('A')), report(changed), {}) == 1
    assert f'A differs over HTTP in {field}' in capsys.readouterr().out


def test_a_listed_difference_passes_only_in_exactly_the_listed_fields():
    changed = {**result('A'), 'skipped': 1, 'delivered': 6}
    first, second = report(result('A')), report(changed)
    listed = {'A': {'differs': ['delivered', 'skipped'], 'reason': 'r'}}
    assert probe.http_gate(first, second, listed) == 0
    assert probe.http_gate(first, second, {'A': {'differs': ['skipped'], 'reason': 'r'}}) == 1
    assert probe.http_gate(first, first, listed) == 1           # no longer differs
    assert probe.http_gate(first, second, {'A': {'differs': ['delivered', 'skipped']}}) == 1


def test_a_contradicted_case_fails_even_if_listed(capsys):
    bad = report({**result('A'), 'outcome': 'contradicted'})
    listed = {'A': {'differs': ['outcome'], 'reason': 'r'}}
    assert probe.http_gate(report(result('A')), bad, listed) == 1
    assert 'A is contradicted' in capsys.readouterr().out


@pytest.mark.parametrize('first, second', [
    (report(result('A'), result('B')), report(result('A'))),
    (report(result('A')), report(result('A'), result('B')))])
def test_a_case_only_one_mode_probed_fails(first, second):
    assert probe.http_gate(first, second, {}) == 1


def test_the_case_not_probed_is_not_compared():
    first = report(result('A'), result('B'))
    assert probe.http_gate(first, report(result('A'), not_probed=['B']), {}) == 0


def test_fewer_than_six_variants_over_http_fails_unless_allowed():
    first = report(result('A'))
    second = report(result('A'), fewer_than_six_variants=['A'])
    assert probe.http_gate(first, second, {}) == 1
    assert probe.http_gate(first, second, {}, {'A': 'r'}) == 0


# A header the client writes itself must not go out a second time.

@pytest.mark.parametrize('name', ['Content-Length', 'content-length', 'Cookie'])
def test_a_header_the_client_writes_itself_is_not_sent_twice(transport, name):
    app = echo_app()
    client = transport.client(app)
    client.set_cookie('a', '1')
    with pytest.raises(CannotSend, match='client writes'):
        client.open('/', method='POST', data={'n': 'v'}, headers={name: '7'})
    assert app.seen == []


@pytest.mark.parametrize('sent', [{'under_score': 'v', 'under-score': 'v'},
                                  {'two-words': 'v', 'TWO-WORDS': 'w'}])
def test_a_header_name_counts_only_with_its_own_value(transport, sent):
    assert transport.client(echo_app()).open('/', headers=sent).undelivered


@pytest.mark.parametrize('value', ['.', '..'])
def test_a_dot_segment_is_refused_as_the_test_client_refuses_it(transport, value):
    with pytest.raises(CannotSend, match='dot segments'):
        transport.client(fast_app()).open('/item', path_value=value)


def test_a_run_that_probed_nothing_fails_the_gate(capsys):
    first = report(result('A'))
    assert probe.http_gate(first, report(not_probed=['A']), {}) == 1
    assert probe.http_gate(report(), report(), {}) == 1
    assert 'no case' in capsys.readouterr().out
