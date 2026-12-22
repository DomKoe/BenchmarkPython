"""Send each case its probe and compare the outcome with the derived label.

Fails if a case is contradicted, or if the cases that are not verifiable or not
reached by the crawler differ from those listed in expected.yaml.

Runs handlers that are deliberately exploitable. Only run it through run.sh,
inside a container without network access.
"""
import argparse
import base64
import contextlib
import io
import json
import pickle
import random
import re
import secrets
import sys
import urllib.parse
from pathlib import Path
from xml.dom import minidom

import flask
import yaml

EXPECTED = Path(__file__).with_name('expected.yaml')
REPO = Path.cwd()
sys.path.insert(0, str(REPO))

import helpers.outbound                                              # noqa: E402
from generator.build import TEMPLATES, layout, load_categories, manifest_path  # noqa: E402
from generator.model import (label, load_components, load_manifest, meta,  # noqa: E402
                             safe_only_by_cross_site)
from generator.model import Component                                # noqa: E402
from generator.render import render_case                              # noqa: E402
from verify.asgi import CannotSend                                # noqa: E402
from verify.listeners import Listeners, loopback_only                  # noqa: E402

TOKEN = re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")
# What the shipped server accepts as a header name: printable ASCII without ':'
# (it ends the name) and '_' (dropped). This is wider than TOKEN, the characters
# RFC 9110 allows. Checked against the server in tests/test_verify.py.
SERVED_NAME = re.compile(r'^[!-9;-^`-~]+$')
SINK_VALUE = re.compile(r'\{@\s*value\s*@\}')
CLIENT_DATA = re.compile(r'\b(param|bar|request|session)\b')
# Outbound calls of the standard library that are spelled with 'request'.
STDLIB_CALLS = re.compile(r'\burllib\.request\b|\bconn\.request\(')
WEAK_RANDOM = ('random', 'getrandbits', 'normalvariate', 'randbytes', 'randint')


LISTENERS = None        # the loopback servers of the experimental suite


@contextlib.contextmanager
def probing(listeners):
    """Point the outbound sinks and the probe placeholders at the listeners."""
    global LISTENERS
    port, LISTENERS = helpers.outbound.PORT, listeners
    helpers.outbound.use_port(listeners.service_port)
    try:
        yield
    finally:
        LISTENERS = None
        helpers.outbound.use_port(port)


def filled(value):
    """value with @service, @target, @tport and @root (the repository) filled in."""
    if isinstance(value, dict):
        return {key: filled(item) for key, item in value.items()}
    if isinstance(value, list):
        return [filled(item) for item in value]
    if not isinstance(value, str) or LISTENERS is None:
        return value
    return (value.replace('@service', f'127.0.0.1:{LISTENERS.service_port}')
            .replace('@target', f'127.0.0.1:{LISTENERS.target_port}')
            .replace('@tport', str(LISTENERS.target_port))
            .replace('@root', str(REPO)))


def substituted(value, case):
    """filled(), and in a text also {case} and @root, which need no listener."""
    value = filled(value)
    if isinstance(value, str):
        value = value.replace('{case}', str(case.number)).replace('@root', str(REPO))
    return value


def delivered(source, value):
    """An object goes out as it is in JSON, and as its text everywhere else."""
    if isinstance(value, str) or source['send'] == 'json':
        return value
    return json.dumps(value, separators=(',', ':'))


class _Pickled:
    def __reduce__(self):
        return exec, ("import helpers.utils; helpers.utils.sharedstr = 'PROBE42'",)


def request_for(case, source, value):
    """Keyword arguments for the test client that deliver value to the case."""
    name, kind = case.name, source['send']
    if kind in ('header', 'referer', 'session_header', 'environ_header') and (
            '\n' in value or '\r' in value):
        raise CannotSend('a header value cannot contain a line break')
    headers, extra = {}, {}
    method = 'POST'
    if kind == 'cookie':
        extra['cookie'] = (name, urllib.parse.quote_plus(value))
    elif kind == 'form':
        extra['data'] = {name: value}
    elif kind == 'query':
        method, extra['query_string'] = 'GET', urllib.parse.urlencode({name: value})
    elif kind == 'form_key':
        extra['data'] = {value: name}
    elif kind == 'header':
        headers[name] = value
    elif kind == 'header_name':
        if not SERVED_NAME.match(value):
            raise CannotSend('the server does not accept these characters in a header name')
        headers[value] = name
    elif kind == 'referer':
        headers['Referer'] = value
    elif kind == 'raw_body':
        extra['data'], extra['content_type'] = value.encode(), 'application/octet-stream'
    elif kind == 'upload':
        extra['data'] = {name: (io.BytesIO(value.encode()), 'value.txt')}
        extra['content_type'] = 'multipart/form-data'
    elif kind in ('json', 'json_text'):
        extra['json'] = {name: value}
    elif kind == 'path':
        method, extra['path_value'] = 'GET', value
    elif kind == 'environ_header':
        headers[f'X-{name}-Flag'] = value
    elif kind == 'session_header':
        method, headers[name] = 'GET', value     # the GET handler fills the session
    else:
        raise ValueError(f'unknown send kind {kind}')
    return dict(method=method, headers=headers, **extra)


PARAMETER_KINDS = ('getparam', 'formparam', 'header', 'cookie')


def crawler_entries(path='data/benchmark-crawler-http.xml'):
    """The generated crawler file, keyed by test name."""
    document = minidom.parse(str(REPO / path))
    return {test.getAttribute('tcName'): dict(
        {kind: [(n.getAttribute('name'), n.getAttribute('value'))
                for n in test.getElementsByTagName(kind)]
         for kind in PARAMETER_KINDS}, tcType=test.getAttribute('tcType'))
        for test in document.getElementsByTagName('benchmarkTest')}


def json_escaped(text):
    """A default as a SPRINGWS entry carries it: the crawler escapes only '"'."""
    for plain, escaped in (('\\', '\\\\'), ('\n', '\\n'), ('\r', '\\r'), ('\t', '\\t')):
        text = text.replace(plain, escaped)
    return text


def crawler_request(entry, case, value):
    """What the BenchmarkUtils crawler would send, with value in the case's slot.

    The slot is wherever the entry carries the case's default value, or its
    default used as a name. As in the crawler, a query parameter means GET,
    except for SPRINGWS: always POST, a JSON body and no query string.
    """
    if not isinstance(value, str):
        raise CannotSend('the crawler sends only strings')
    spring = entry['tcType'] == 'SPRINGWS'
    default = json_escaped(case.default) if spring else case.default
    filled, found = {}, False
    for kind in PARAMETER_KINDS:
        filled[kind] = []
        for name, current in ([] if spring and kind == 'getparam' else entry[kind]):
            if current == case.name and name == default:
                name, found = value, True
            elif current == default and current != '':
                current, found = value, True
            filled[kind].append((name, current))
    if not found:
        raise CannotSend('the crawler entry has no place for the value')
    headers = {'Content-Type': 'application/json'} if spring else {}
    for name, current in filled['header']:
        if not TOKEN.match(name) or '\n' in current:
            raise CannotSend('not a valid HTTP header')
        headers[name] = current
    request = dict(method='GET' if filled['getparam'] else 'POST', headers=headers,
                   query_string=urllib.parse.urlencode(filled['getparam']))
    if spring:
        # As SpringTestCaseRequest builds it: only the double quote is escaped.
        request['data'] = ('{' + ','.join(
            '"%s":"%s"' % (name, current.replace('"', '\\"'))
            for name, current in filled['formparam']) + '}').encode()
    elif filled['formparam']:
        request['data'] = dict(filled['formparam'])
    for name, current in filled['cookie']:
        request['cookie'] = (name, current if spring else urllib.parse.quote(current, safe=''))
    return request


class NotObserved(Exception):
    pass


def as_received(source, text):
    """The text as the handler sees it: the server title-cases header names."""
    return text.title() if source['send'] == 'header_name' else text


def observe(app, case, source, value, probe, check, request=None):
    """Send value once; return (exploit observed, HTTP status, body)."""
    called = []
    originals = {f: getattr(random, f) for f in WEAK_RANDOM}
    stored = REPO / 'testfiles' / 'passwordFile.txt'
    marker = REPO / as_received(source, f'probe-{case.number}')
    marker.unlink(missing_ok=True)
    target = REPO / 'helpers' / 'resources' / 'xxe.txt'
    if source['send'] == 'header_name' and target.exists():
        # A file outside testfiles/ whose name survives the title-casing.
        (REPO / as_received(source, target.name)).write_bytes(target.read_bytes())
    stored.write_text('')
    client = app.test_client()
    request = request or request_for(case, source, value)
    if 'cookie' in request:
        # The test client ignores a hand written Cookie header.
        client.set_cookie(*request.pop('cookie'))
    if check == 'listener':
        LISTENERS.reset()
    try:
        if check == 'weak_random':
            for f, original in originals.items():
                setattr(random, f, lambda *a, _o=original: called.append(1) or _o(*a))
        response = client.open(f'/benchmark/{case.group}/{case.name}', **request)
        body = response.get_data(as_text=True)
    finally:
        for f, original in originals.items():
            setattr(random, f, original)

    if check is None:                           # only the request matters
        hit = False
    elif check == 'listener':
        # A local file read this way reaches no listener, so look for its text.
        hit = LISTENERS.hit() or 'XXE Attack SUCCESSFUL' in body
    elif check == 'body':
        expected = probe['expect']
        expected = [expected] if isinstance(expected, str) else expected
        # Markup only runs in a browser if the answer says it is HTML.
        if (any('<script' in text for text in expected)
                and 'text/html' not in response.headers.get('Content-Type', '')):
            expected = [None]
        if expected == [None]:
            hit = False
        elif source['send'] == 'header_name':   # the name's letter case is lost
            hit = all(text.lower() in body.lower() for text in expected)
        else:
            hit = all(text in body for text in expected)
    elif check == 'redirect':
        hit = response.headers.get('Location', '').startswith(probe['expect'])
    elif check == 'session':
        with client.session_transaction() as session:
            # Header names lose their letter case on the way.
            hit = probe['expect'].lower() in json.dumps(dict(session)).lower()
    elif check == 'file_created':
        hit = marker.exists()
    elif check == 'weak_digest':
        digests = re.findall(r"hash_value=b'([^']*)'", stored.read_text())
        if not digests:
            raise CannotSend('no digest was stored')
        hit = len(base64.b64decode(digests[-1])) <= 20     # MD5 or SHA-1
    elif check == 'weak_random':
        hit = bool(called)
    elif check == 'insecure_cookie':
        cookies = [c for c in response.headers.getlist('Set-Cookie') if c.startswith('SomeCookie=')]
        if not cookies:
            raise CannotSend('no cookie was set')
        hit = any('; Secure' not in c for c in cookies)
    else:
        raise ValueError(f'unknown check {check}')
    return hit, response.status_code, body


def prepare(case, library, categories, rule='pattern'):
    """The components' probe settings and the payload for one case."""
    sink = meta(library, 'sinks', case.sink, rule)
    source = meta(library, 'sources', case.source, rule)
    # A source may need its own payload; a payload the sink sets still wins.
    probe = {**categories[sink['category']]['probe'],
             **source.get('probe', {}).get(sink['category'], {}), **sink.get('probe', {})}
    payload = delivered(source, substituted(probe['payload'], case))
    if payload == '@pickle':
        payload = base64.urlsafe_b64encode(pickle.dumps(_Pickled())).decode()
    # Some flows cut characters off the end; give them something to cut.
    padding = meta(library, 'flows', case.flow, rule).get('probe_padding', '')
    if isinstance(payload, str):
        payload += padding
    probe['benign'] = filled(probe['benign']) + padding
    return sink, source, probe, payload


def attack_that_works(app, case, library, categories, source, sink, probe, rule):
    """Send a safe case every listed attack; return the first one that succeeds.

    One failing probe does not show that a case is safe.
    """
    padding = meta(library, 'flows', case.flow, rule).get('probe_padding', '')
    for attack in (categories[sink['category']].get('attacks', [])
                   + sink.get('attacks', [])):
        value = delivered(source, substituted(attack, case))
        if padding and isinstance(value, str):
            value += padding
        try:
            hit, _, _ = observe(app, case, source, value, probe, probe['check'])
        except CannotSend:
            continue                        # not something this source can carry
        if hit:
            return value
    return None


def error_texts(sink):
    """What the sink answers when it fails or refuses its input, as a list."""
    texts = sink.get('error_text', [])
    return [texts] if isinstance(texts, str) else texts


def send_harmless(app, case, source, sink, probe):
    """Send the benign value; return (problem, error text found).

    problem is empty if the value was accepted. The error text is None unless
    the sink answered, but from one of its own error or rejection branches.
    """
    _, status, body = observe(app, case, source, probe['benign'], probe, probe['check'])
    if status >= 400:
        return f'harmless request returns {status}', None
    for text in error_texts(sink):
        if text in body:
            return f'harmless request ends on the error path: "{text}"', text
    success = sink.get('success_text', '')
    if success not in body:
        return f'harmless request does not produce the success text "{success}"', None
    return '', None


def handler_app(case, library, **names):
    """An app with just this case's handler, rendered in memory from the components.

    names are made visible to the handler's module.
    """
    framework = library.get('sources', case.source).meta.get('framework')
    module = f'module-{framework}.py.j2' if framework else 'module.py.j2'
    template = (TEMPLATES / module).read_text(encoding='utf-8')
    namespace = {}
    exec(compile(render_case(case, library, template, ''), f'<{case.name}>', 'exec'),
         namespace)
    namespace.update(names)
    if framework == 'fastapi':
        from verify import asgi
        return asgi.application(namespace['init'])
    app = flask.Flask(__name__)
    app.secret_key = secrets.token_bytes()              # for the session sources
    namespace['init'](app)
    return app


def recording_app(case, library, record):
    """The case's handler, with a call to record in the place of its sink.

    Built in memory from the components; no generated file is read or written.
    The value handed over is the variable the real sink would use.
    """
    class Recording:
        def get(self, kind, name):
            if kind != 'sinks':
                return library.get(kind, name)
            return Component(kind, name, {}, '\t\trecord({@ value @}, locals().get("param"))\n'
                                             '\t\treturn "recorded"\n')

    return handler_app(case, Recording(), record=record)


def reads_only_its_value(body):
    """Does the sink's code read client data only where it says {@ value @}?

    Only that variable is observed, so another way in would go unnoticed.
    """
    rest, found = SINK_VALUE.subn('', body)
    return found > 0 and not CLIENT_DATA.search(STDLIB_CALLS.sub('', rest))


def sink_input(case, library, source, probe, payload, rule='pattern'):
    """The value that reaches the sink, if it does not come from the client.

    Sends the attack, the harmless value and an unrelated one. Raises
    NotObserved unless all three put the same text, free of the attack, in the
    variable the sink reads, and that variable is the only way the sink can
    read client data.
    """
    if not reads_only_its_value(library.get('sinks', case.sink).body):
        raise NotObserved('the sink may read client data other than through its value')
    records = []
    app = recording_app(case, library, lambda *seen: records.append(seen))
    entered = []
    for value in (payload, probe['benign'], secrets.token_hex(8)):
        records.clear()
        _, status, _ = observe(app, case, source, value, probe, None)
        if status >= 400:
            raise NotObserved(f'request returns {status}')
        if len(records) != 1:
            raise NotObserved('the line before the sink was not reached')
        entering, param = records[0]
        # A value that never arrived would look like a dropped one.
        if source['controllable'] and param != as_received(source, value):
            raise NotObserved('the source did not receive the value sent')
        if not isinstance(entering, (str, bytes)):
            raise NotObserved(f'the sink receives a value of type {type(entering).__name__}, not text')
        entered.append(entering)
    if len({(type(v), v) for v in entered}) != 1:
        raise NotObserved('what the sink receives depends on the client value')
    value = entered[0]
    text = value.decode('latin-1') if isinstance(value, bytes) else str(value)
    padding = meta(library, 'flows', case.flow, rule).get('probe_padding', '')
    # Flows with padding cut it off again, so look for the payload without it.
    attack = payload[:len(payload) - len(padding)] if isinstance(payload, str) else str(payload)
    if attack.lower() in text.lower():
        raise NotObserved('what the sink receives contains the attack')
    return value


def rejects_harmless(app, case, library, categories, rule='pattern'):
    """Does the sink refuse even the benign value? Lists rejects_all cases."""
    sink, source, probe, _ = prepare(case, library, categories, rule)
    return send_harmless(app, case, source, sink, probe)[1] is not None


def verify(app, case, library, categories, rule='pattern'):
    """Return (outcome, detail): confirmed, contradicted or not verifiable."""
    sink, source, probe, payload = prepare(case, library, categories, rule)
    vulnerable = label(case, library, rule)
    flow = meta(library, 'flows', case.flow, rule)
    try:
        if safe_only_by_cross_site(case, library, rule):
            raise CannotSend('an attacker cannot send this in a victim request')
        if source['send'] == 'header_name' and sink['category'] == 'deserialization':
            raise CannotSend("header names lose their letter case, which this probe's payload needs")
        hit, status, _ = observe(app, case, source, payload, probe, probe['check'])
        if hit == vulnerable and not vulnerable:
            worked = attack_that_works(
                app, case, library, categories, source, sink, probe, rule)
            if worked is not None:
                return 'contradicted', f'labelled safe, yet {worked!r} succeeds'[:240]
            # A failing probe only counts if a harmless request still works.
            problem, rejected = send_harmless(app, case, source, sink, probe)
            if sink.get('rejects_all'):
                if not problem:
                    return 'contradicted', 'declared to reject every input, accepts a harmless one'
                if rejected:
                    problem = ''            # as declared
            if problem:
                if not rejected or (source['controllable'] and flow['taint'] == 'preserves'):
                    return 'not verifiable', problem
                # The sink fails on what it gets. Is that ever the client value?
                problem += '; by its source and flow the client value never reaches the sink'
                try:
                    value = sink_input(case, library, source, probe, payload, rule)
                except Exception as error:
                    return 'not verifiable', f'{problem} (not observed: {error})'[:240]
                return 'confirmed', (f'{problem}: the sink receives {repr(value)[:80]} '
                                     'for all three values sent (attack, harmless, random)')
    except CannotSend as reason:
        return 'not verifiable', str(reason)
    except Exception as error:                  # reported, never swallowed
        return 'not verifiable', f'{type(error).__name__}: {error}'[:160]
    if hit == vulnerable:
        return 'confirmed', ''
    return 'contradicted', f'labelled {"vulnerable" if vulnerable else "safe"}, status {status}'


def examine(app, case, library, categories, rule='pattern'):
    """Return (outcome, detail, rejects): verify(), and whether every input is refused."""
    outcome, detail = verify(app, case, library, categories, rule)
    if not meta(library, 'sinks', case.sink, rule).get('rejects_all'):
        return outcome, detail, False
    try:
        return outcome, detail, rejects_harmless(app, case, library, categories, rule)
    except Exception as error:                  # reported, never swallowed
        problem = f'rejection check failed: {type(error).__name__}: {error}'[:160]
        if outcome == 'confirmed':
            outcome = 'not verifiable'
        return outcome, '; '.join(filter(None, (detail, problem))), False


def reachable_by_crawler(app, case, library, categories, entry, rule='pattern'):
    """Can the probe succeed using only the generated crawler entry?"""
    sink, source, probe, payload = prepare(case, library, categories, rule)
    try:
        request = crawler_request(entry, case, payload)
        hit, _, _ = observe(app, case, source, payload, probe, probe['check'], request)
    except Exception:
        return False
    return hit


def load_expected():
    return yaml.safe_load(EXPECTED.read_text(encoding='utf-8'))


def gate(report, expected):
    """Print how the report differs from what is expected; return the exit status.

    Only case names are compared: the reasons in the file are documentation.
    """
    outcomes = {o: [r['case'] for r in report['cases'] if r['outcome'] == o]
                for o in ('contradicted', 'not verifiable')}
    problems = [f'{name} is contradicted' for name in outcomes['contradicted']]
    for key, what, actual in (
            ('not_verifiable', 'not verifiable', outcomes['not verifiable']),
            ('not_reached_by_crawler', 'not reached by the crawler',
             report['not_reached_by_crawler'])):
        listed = set(expected[key] or ())
        problems += [f'{name} is {what} but not listed in expected.yaml'
                     for name in sorted(set(actual) - listed)]
        problems += [f'{name} is listed as {key}, which it no longer is'
                     for name in sorted(listed - set(actual))]
    for problem in problems:
        print('FAIL:', problem)
    return 1 if problems else 0


def run_suite(app, name, report_path, expected):
    """Probe one suite, write its report and return the gate's exit status."""
    library, categories = load_components(), load_categories()
    release, cases = load_manifest(manifest_path(name))
    rule = release.get('labelling', 'pattern')
    entries = crawler_entries(layout(release)['crawler'])
    results, rejecting = [], []
    for case in cases:
        outcome, detail, rejects = examine(app, case, library, categories, rule)
        results.append(dict(case=case.name, source=case.source, flow=case.flow, sink=case.sink,
                            vulnerable=label(case, library, rule), outcome=outcome, detail=detail))
        if results[-1]['vulnerable'] and outcome == 'confirmed':
            results[-1]['crawler'] = reachable_by_crawler(
                app, case, library, categories, entries[case.name], rule)

        if rejects:
            rejecting.append(case.name)

    used = {(k, getattr(c, a)) for c in cases for k, a in
            (('sources', 'source'), ('flows', 'flow'), ('sinks', 'sink'))}
    confirmed = {(k, r[a]) for r in results if r['outcome'] == 'confirmed' for k, a in
                 (('sources', 'source'), ('flows', 'flow'), ('sinks', 'sink'))}
    report = dict(
        totals={o: sum(r['outcome'] == o for r in results)
                for o in ('confirmed', 'contradicted', 'not verifiable')},
        unconfirmed_components=sorted(f'{k}/{n}' for k, n in used - confirmed),
        safe_because_every_input_is_rejected=rejecting,
        not_reached_by_crawler=[r['case'] for r in results if r.get('crawler') is False],
        cases=results)
    report_path.write_text(json.dumps(report, indent=1) + '\n')
    print(f'{name} suite:', json.dumps(report['totals']))
    print('components without a confirmed case:', report['unconfirmed_components'] or 'none')
    print('cases that are safe because every input is rejected:', len(rejecting))
    print('confirmed vulnerable cases the crawler entry cannot exercise:',
          len(report['not_reached_by_crawler']))
    for result in results:
        if result['outcome'] == 'contradicted':
            print(' contradicted:', result['case'], result['sink'], result['detail'])
    return gate(report, expected)


def experimental_report(report_path):
    return report_path.with_name(f'{report_path.stem}-experimental.json')


def fastapi_report(report_path):
    return report_path.with_name(f'{report_path.stem}-fastapi.json')


def main():
    from verify import asgi

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=Path('/out/verification.json'))
    args = parser.parse_args()
    from app import app

    expected = load_expected()
    status = run_suite(app, 'extended', args.report, expected)
    with Listeners() as listeners, loopback_only(), probing(listeners):
        status |= run_suite(app, 'experimental', experimental_report(args.report),
                            expected['experimental'])
    from app_fastapi import app as fastapi_app
    with loopback_only():
        status |= run_suite(asgi.App(fastapi_app), 'fastapi', fastapi_report(args.report),
                            expected['fastapi'])
    return status


if __name__ == '__main__':
    sys.exit(main())
