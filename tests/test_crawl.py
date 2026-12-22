"""The parts of verify/crawl.py that need neither Java nor a container."""
from xml.dom import minidom

import flask
import pytest

from generator.model import Case
from verify import crawl, probe, served
from verify.asgi import CannotSend

CASE = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')


def entry(tc_type='SERVLET', **kinds):
    return dict({kind: kinds.get(kind, []) for kind in probe.PARAMETER_KINDS}, tcType=tc_type)


def test_filling_an_entry_puts_the_value_in_the_slot():
    filled = probe.crawler_fill(entry(header=[(CASE.default, CASE.name)]), CASE, '../a')
    assert filled['header'] == [('../a', CASE.name)]


def test_filling_an_entry_without_a_slot_cannot_be_done():
    with pytest.raises(CannotSend):
        probe.crawler_fill(entry(), CASE, 'x')


def test_a_request_is_read_back_from_its_bytes():
    raw = (b'POST /a?k=%C3%A9 HTTP/1.1\r\nContent-Type: application/x-www-form-urlencoded\r\n'
           b'x/y: \xe9\r\nHost: localhost:8443\r\nContent-Length: 5\r\n\r\nk=%E9')
    assert crawl.meaning(raw) == {
        'method': 'POST', 'path': '/a', 'query': [('k', '\xc3\xa9')],
        'content-type': ['application/x-www-form-urlencoded'],
        'headers': [('x/y', '\xe9')], 'cookie': [], 'body': [('k', '\xe9')]}


def test_the_headers_a_client_adds_on_its_own_are_not_compared():
    plain = b'POST /a HTTP/1.1\r\nHost: a\r\n\r\n'
    noisy = (b'POST /a HTTP/1.1\r\nHost: b\r\nUser-Agent: c\r\nAccept-Encoding: gzip\r\n'
             b'Connection: keep-alive\r\nContent-Length: 0\r\n\r\n')
    assert crawl.differing(plain, noisy) == []


def test_differing_names_what_differs():
    model = b'POST /a HTTP/1.1\r\nh: 1\r\nCookie: c=1\r\n\r\nk=v'
    real = b'GET /a?q=1 HTTP/1.1\r\nh: 2\r\n\r\nk=w'
    assert crawl.differing(model, real) == ['body', 'cookie', 'headers', 'method', 'query']


def test_cookies_the_crawler_kept_from_earlier_answers_can_be_taken_out():
    raw = b'POST /a HTTP/1.1\r\nCookie: c=1\r\nHost: a\r\nCookie: s=2\r\n\r\nbody'
    assert crawl.without_kept_cookies(raw, 1) == b'POST /a HTTP/1.1\r\nCookie: c=1\r\nHost: a\r\n\r\nbody'
    assert b'Cookie' not in crawl.without_kept_cookies(raw, 0)


def test_the_entries_written_for_the_crawler_read_back_as_they_were(tmp_path):
    value = 'a"b<c>&d\ne\tf\r é\\'
    filled = entry('SPRINGWS', header=[(value, value)], formparam=[('n', value)])
    path = tmp_path / 'crawl.xml'
    path.write_text(crawl.crawler_xml([('BenchmarkTest00001', 'https://localhost:8443/x', filled)]),
                    encoding='utf-8')
    test, = minidom.parse(str(path)).getElementsByTagName('benchmarkTest')
    assert test.getAttribute('URL') == 'https://localhost:8443/x'
    assert test.getAttribute('tcType') == 'SPRINGWS'
    for tag in ('header', 'formparam'):
        node, = test.getElementsByTagName(tag)
        assert node.getAttribute('value') == value


def test_a_value_xml_cannot_carry_is_refused():
    with pytest.raises(CannotSend):
        crawl.crawler_xml([('n', 'u', entry(formparam=[('n', 'a\x00b')]))])


def test_a_crawl_that_gives_up_goes_on_after_the_case_it_could_not_build():
    runs = []

    def run(names):
        runs.append(list(names))
        if 'b' in names:
            return set(names[:names.index('b')]), 'ERROR: Problem crawling\nsome.Error: bad\n\tat x'
        return set(names), ''

    received, failed = crawl.crawl_all(['a', 'b', 'c'], run)
    assert runs == [['a', 'b', 'c'], ['c']]
    assert received == {'a', 'c'}
    assert failed == {'b': 'some.Error: bad'}


def test_a_case_that_never_arrives_is_reported():
    received, failed = crawl.crawl_all(['a', 'b'], lambda names: ({'a'}, 'output'))
    assert received == {'a'}
    assert failed == {'b': 'sent nothing that arrived'}


def test_a_crawl_that_fails_before_any_request_stops():
    with pytest.raises(RuntimeError):
        crawl.crawl_all(['a'], lambda names: (set(), 'ERROR: no java'))


# What the crawler was seen to do, which the model has to do too.

def test_a_header_name_with_a_slash_is_sent():
    request = probe.crawler_request(entry(header=[(CASE.default, CASE.name)]), CASE, '../a/b')
    assert request['headers']['../a/b'] == CASE.name


@pytest.mark.parametrize('name', ['a b', 'a:b', 'a_b'])
def test_a_header_name_the_server_would_not_hand_on_is_refused(name):
    with pytest.raises(CannotSend):
        probe.crawler_request(entry(header=[(CASE.default, CASE.name)]), CASE, name)


def test_a_header_loses_the_characters_http_client_replaces():
    value = 'a\r\nb\tc\x85d\u0142e\U0001f600f\xe9'
    headers = probe.crawler_build(entry(header=[('h', value), ('n\n\u0142', '1')]))['headers']
    assert headers['h'] == 'a  b\tc?d?e??f\xe9'
    assert headers['n??'] == '1'


def test_a_servlet_request_always_says_it_is_a_form():
    for kinds in ({}, {'getparam': [('k', 'v')]}, {'header': [('h', 'v')]}):
        assert probe.crawler_build(entry(**kinds))['headers']['Content-Type'] == \
            'application/x-www-form-urlencoded'


def test_a_form_is_encoded_as_latin_1_and_keeps_repeated_names():
    request = probe.crawler_build(entry(formparam=[('k', '\x85\u0142 +'), ('k', '')]))
    assert request['data'] == b'k=%85%3F+%2B&k='


def test_a_cookie_is_encoded_as_java_does():
    request = probe.crawler_build(entry(cookie=[('c', 'a b~*_.-/\xe9')]))
    assert request['cookie'] == ('c', 'a%20b%7E*_.-%2F%C3%A9')


def clean_report():
    def run():
        return {'not_arrived': {}, 'differences': {}}

    attack = dict(run(), not_written={'w': 'no place'})
    return {'extended': {'shipped': run(), 'attack': attack, 'outcome_changed_by_kept_cookies': [],
                         'real_not_reached': {'a': 'why'}, 'model_not_reached': ['a']}}


def expected(not_reached=('a',), not_written=('w',)):
    return {'not_reached_by_crawler': dict.fromkeys(not_reached, ''),
            'not_written_by_crawler': list(not_written)}


def test_a_crawl_as_expected_has_no_problem():
    assert crawl.problems(clean_report(), expected()) == []


@pytest.mark.parametrize('run', ['shipped', 'attack'])
@pytest.mark.parametrize('key, value', [
    ('not_arrived', {'b': 'refused'}), ('differences', {'body': ['b']})])
def test_a_request_that_is_missing_or_differs_fails_the_crawl(run, key, value):
    report = clean_report()
    report['extended'][run][key] = value
    line, = crawl.problems(report, expected())
    assert 'b' in line and run in line


@pytest.mark.parametrize('listed', [{}, {'a': '', 'c': ''}])
def test_reach_other_than_expected_fails_the_crawl(listed):
    assert len(crawl.problems(clean_report(), expected(not_reached=listed))) == 2


@pytest.mark.parametrize('listed', [(), ('w', 'x')])
def test_payloads_written_other_than_expected_fail_the_crawl(listed):
    line, = crawl.problems(clean_report(), expected(not_written=listed))
    assert ('w' if not listed else 'x') in line


def test_an_outcome_changed_by_kept_cookies_fails_the_crawl():
    report = clean_report()
    report['extended']['outcome_changed_by_kept_cookies'] = ['k']
    line, = crawl.problems(report, expected())
    assert 'k' in line and 'cookie' in line


def test_a_request_to_the_left_out_case_fails_the_crawl():
    line, = crawl.problems(clean_report(), expected(), ['POST /x HTTP/1.1'])
    assert 'POST /x' in line


# Case 657 is left out: nothing may be sent to it, on any path.

LEFT_OUT_REQUESTS = [
    f'POST /benchmark/x/{served.LEFT_OUT} HTTP/1.1\r\n\r\n'.encode(),
    b'GET /benchmark/x/BenchmarkTest0065%37?a=b HTTP/1.1\r\n\r\n']


def fake_app(seen):
    app = flask.Flask(__name__)

    @app.route('/<path:path>', methods=['GET', 'POST'])
    def answer(path):
        seen.append(path)
        return 'ran'

    return app


@pytest.mark.parametrize('raw', LEFT_OUT_REQUESTS)
def test_a_replay_is_not_sent_to_the_left_out_case(raw):
    seen = []
    with served.Transport() as transport:
        with pytest.raises(crawl.LeftOut):
            crawl.Replaying(transport).client(fake_app(seen)).open('', raw)
    assert seen == []


@pytest.mark.parametrize('raw', LEFT_OUT_REQUESTS)
def test_the_recorder_does_not_forward_to_the_left_out_case(raw):
    seen = []
    recorder = crawl.Recorder.__new__(crawl.Recorder)       # no socket, no certificate
    recorder.left_out = []
    with served.Transport() as transport:
        recorder.expect({}, crawl.forwarder(transport, fake_app(seen)))
        answer = recorder._answer(raw)
    assert seen == [] and answer.startswith(b'HTTP/1.1 400 ')
    assert recorder.left_out == [raw.split(b'\r\n')[0].decode()]
