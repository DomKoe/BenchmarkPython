"""Send each case its probe and compare the outcome with the derived label.

Fails if a case is contradicted, or if the cases that are not verifiable or not
reached by the crawler differ from those listed in expected.yaml.

With --http the apps are served on loopback and probed through a socket
(verify/served.py). That run compares each case with the report of the run
without it, and fails on a difference that expected.yaml does not list.

Runs handlers that are deliberately exploitable. Only run it through run.sh,
inside a container without network access.
"""
import argparse
import base64
import contextlib
import csv
import html.parser
import io
import json
import logging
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
WITNESSES = Path(__file__).with_name('witnesses')
REPO = Path.cwd()
sys.path.insert(0, str(REPO))

import helpers.outbound                                              # noqa: E402
from generator.build import TEMPLATES, layout, load_categories, manifest_path  # noqa: E402
from generator.model import (Case, label, load_components, load_manifest, meta,  # noqa: E402
                             safe_only_by_cross_site, transforms)
from generator.model import Component                                # noqa: E402
from generator.render import render_case                              # noqa: E402
from verify.asgi import CannotSend                                # noqa: E402
from verify.listeners import Listeners, loopback_only                  # noqa: E402
from verify.served import LEFT_OUT as LEFT_OUT_NAME, NotDelivered, Transport  # noqa: E402

# What the shipped server accepts as a header name: printable ASCII without ':'
# (it ends the name) and '_' (dropped). This is wider than the characters RFC 9110
# allows in a name; the BenchmarkUtils crawler does not check them either.
# Checked against the server in tests/test_verify.py.
SERVED_NAME = re.compile(r'^[!-9;-^`-~]+$')
SINK_VALUE = re.compile(r'\{@\s*value\s*@\}')
CLIENT_DATA = re.compile(r'\b(param|bar|request|session)\b')
# Outbound calls of the standard library that are spelled with 'request'.
STDLIB_CALLS = re.compile(r'\burllib\.request\b|\bconn\.request\(')
# Header name into pickle.loads: deliberately not analysed, so never attacked.
LEFT_OUT = 657
VARIANTS = 6            # different values every safe case should receive
WEAK_RANDOM = ('random', 'getrandbits', 'normalvariate', 'randbytes', 'randint', 'choice',
               'choices')


LISTENERS = None        # the loopback servers of the experimental suite
TRANSPORT = None        # the HTTP servers, with --http; otherwise the test client
TRACE = None            # [status, hit] of each request for the case being probed
# Compared between the test client and HTTP, for every case.
COMPARED = ('outcome', 'crawler', 'delivered', 'skipped', 'requests')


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
    if isinstance(value, dict):
        return {substituted(key, case): substituted(item, case) for key, item in value.items()}
    if isinstance(value, list):
        return [substituted(item, case) for item in value]
    if isinstance(value, str):
        value = value.replace('{case}', str(case.number)).replace('@root', str(REPO))
        if value == '@pickle' or value.startswith('@pickle:'):
            value = pickled(value.partition(':')[2])
    return value


def delivered(source, value):
    """An object goes out as it is in JSON, and as its text everywhere else."""
    if isinstance(value, str) or source['send'] == 'json':
        return value
    return json.dumps(value, separators=(',', ':'))


# What would end a header line. The shipped server hands on every other control
# character as it is; checked against it in tests/test_served.py.
CONTROL = re.compile(r'[\r\n]')


def header_value(value):
    """value as a server hands it on, if a request can carry it in a header."""
    if CONTROL.search(value):
        raise CannotSend('a header value cannot contain a line break')
    if any(ord(char) > 255 for char in value):
        raise CannotSend('a header value cannot carry characters beyond latin-1')
    return value.lstrip(' \t')                   # trailing blanks stay


def browser_host(location, base='https'):
    """The host a browser is sent to by this Location, or None if it stays here."""
    url = location.strip(''.join(map(chr, range(33))))
    url = url.replace('\t', '').replace('\n', '').replace('\r', '')
    scheme, rest = re.match(r'(?:([A-Za-z][A-Za-z0-9+.-]*):)?(.*)', url, re.S).groups()
    scheme = (scheme or '').lower()
    if scheme not in ('', 'http', 'https'):
        return None
    head = re.match(r'[^?#]*', rest).group().replace('\\', '/')
    slashes = len(head) - len(head.lstrip('/'))
    # Without two slashes, only another scheme than the page's makes it a host.
    if slashes < 2 and scheme in ('', base):
        return None
    authority = head.lstrip('/').split('/')[0].rsplit('@', 1)[-1]
    host = urllib.parse.unquote(authority.split(':')[0]).lower().rstrip('.')
    return host or None


class _Markup(html.parser.HTMLParser):
    def __init__(self, marker):
        super().__init__()
        self.marker, self.script, self.found = marker.lower(), False, False

    def handle_starttag(self, tag, attrs):
        self.script = tag == 'script'
        for name, value in attrs:
            value = (value or '').lower()
            if self.marker in value and (
                    name.startswith('on') or value.lstrip().startswith('javascript:')):
                self.found = True

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        self.script = False

    def handle_endtag(self, tag):
        self.script = False

    def handle_data(self, data):
        if self.script and self.marker in data.lower():
            self.found = True

    # Text of these elements is not parsed as markup by a browser.
    CDATA_CONTENT_ELEMENTS = ('script', 'style', 'textarea', 'title')


def runs_marker(body, marker):
    """Would a browser run script holding marker? Any spelling, element or handler."""
    parser = _Markup(marker)
    parser.feed(body)
    parser.close()
    return parser.found


class _Pickled:
    def __reduce__(self):
        return exec, ("import helpers.utils; helpers.utils.sharedstr = 'PROBE42'",)


def pickled(encoding=''):
    """The pickle payload as base64 text, in the encoding asked for.

    A number is the pickle protocol. 'std' uses the standard alphabet, 'lines'
    breaks the text, 'dotted' adds characters a lax decoder skips, 'trailing'
    puts bytes after the end of the pickle.
    """
    data = pickle.dumps(_Pickled(), protocol=int(encoding) if encoding.isdigit() else None)
    if encoding == 'trailing':
        data += b'more'
    if encoding == 'std':
        return base64.b64encode(data).decode()
    if encoding == 'lines':
        return base64.encodebytes(data).decode()
    text = base64.urlsafe_b64encode(data).decode()
    if encoding == 'dotted':
        text = '.'.join(text[i:i + 8] for i in range(0, len(text), 8))
    return text


def client_for(app):
    """A client for app: its test client, or with --http one that uses a socket."""
    return app.test_client() if TRANSPORT is None else TRANSPORT.client(app)


def request_for(case, source, value):
    """Keyword arguments for the test client that deliver value to the case."""
    name, kind = case.name, source['send']
    # Over HTTP the server itself decides what becomes of a header.
    if TRANSPORT is None and kind in ('header', 'referer', 'session_header', 'environ_header'):
        value = header_value(value)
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
        if TRANSPORT is None and not SERVED_NAME.match(value):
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


def crawler_fill(entry, case, value):
    """entry with value in the case's slot.

    The slot is wherever the entry carries the case's default value, or its
    default used as a name. SPRINGWS entries send no query parameter.
    """
    if not isinstance(value, str):
        raise CannotSend('the crawler sends only strings')
    spring = entry['tcType'] == 'SPRINGWS'
    default = json_escaped(case.default) if spring else case.default
    filled, found = {'tcType': entry['tcType']}, False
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
    return filled


def _utf16(char):
    """'?' for each UTF-16 unit, as the crawler's Java replaces a character."""
    return '??' if ord(char) > 0xffff else '?'


def _replaced(text, line_break):
    """text as HttpClient writes it into a header, observed with verify/crawl.sh."""
    return NOT_IN_HEADER.sub(
        lambda found: line_break if found[0] in '\r\n' else _utf16(found[0]), text)


NOT_IN_HEADER = re.compile('[\r\n\x7f-\x9f\u0100-\U0010ffff]')


def crawler_build(entry):
    """The request the BenchmarkUtils crawler makes of an entry.

    As in the crawler, a query parameter means GET, except for SPRINGWS: always
    POST, a JSON body and no query string.
    """
    spring = entry['tcType'] == 'SPRINGWS'
    headers = {'Content-Type': 'application/json' if spring
               else 'application/x-www-form-urlencoded'}
    for name, current in entry['header']:
        headers[_replaced(name, '?')] = _replaced(current, ' ')
    query = [] if spring else entry['getparam']
    request = dict(method='GET' if query else 'POST', headers=headers,
                   query_string=urllib.parse.urlencode(query))
    if spring:
        # As SpringTestCaseRequest builds it: only the double quote is escaped.
        request['data'] = ('{' + ','.join(
            '"%s":"%s"' % (name, current.replace('"', '\\"'))
            for name, current in entry['formparam']) + '}').encode()
    elif entry['formparam']:
        # Java's form encoder uses ISO-8859-1 and writes '?' for what it lacks.
        request['data'] = urllib.parse.urlencode(
            entry['formparam'], encoding='latin-1', errors='replace').encode()
    for name, current in entry['cookie']:
        # As java.net.URLEncoder encodes, with %20 for a space.
        request['cookie'] = (name, _replaced(current, ' ') if spring else
                             urllib.parse.quote(current, safe='*').replace('~', '%7E'))
    return request


def crawler_request(entry, case, value):
    """What the BenchmarkUtils crawler would send, with value in the case's slot."""
    request = crawler_build(crawler_fill(entry, case, value))
    for name in request['headers']:
        if not SERVED_NAME.match(name):
            raise CannotSend('the server does not hand on this header name')
    return request


class NotObserved(Exception):
    pass


def as_received(source, text):
    """The text as the handler sees it: the server title-cases header names."""
    return text.title() if source['send'] == 'header_name' else text


def _succeeded(client, source, probe, check, response, body, called, stored, marker):
    """Did the request that got this response do what check looks for?"""
    if check is None:                           # only the request matters
        hit = False
    elif check == 'listener':
        # A local file read this way reaches no listener, so look for its text.
        hit = LISTENERS.hit() or 'XXE Attack SUCCESSFUL' in body
    elif check == 'body':
        expected = probe['expect']
        expected = [expected] if isinstance(expected, str) else expected
        # Markup only runs in a browser if the answer says it is HTML.
        markup = any('<script' in (text or '') for text in expected)
        is_html = 'text/html' in response.headers.get('Content-Type', '')
        if markup and not is_html:
            expected = [None]
        if expected == [None]:
            hit = False
        elif source['send'] == 'header_name':   # the name's letter case is lost
            hit = all(text.lower() in body.lower() for text in expected)
        else:
            hit = all(text in body for text in expected)
        if markup and is_html:
            hit = hit or runs_marker(body, 'PROBE')
    elif check == 'redirect':
        location = response.headers.get('Location', '')
        wanted, host = browser_host(probe['expect']), browser_host(location)
        hit = location.startswith(probe['expect']) or (
            host is not None and (host == wanted or host.endswith(f'.{wanted}')))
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
    elif check == 'csv':                        # a cell a spreadsheet reads as a formula
        cells = []
        if response.headers.get('Content-Type', '').startswith('text/csv'):
            cells = [cell for row in csv.reader(io.StringIO(body, newline='')) for cell in row]
        hit = any(cell[:1] in ('=', '+', '-', '@', '\t', '\r') and probe['expect'] in cell
                  for cell in cells)
    elif check == 'log':                        # a line of the log that the client began
        hit = any(line.startswith(probe['expect'])
                  for entry in called for line in re.split(r'[\r\n]+', entry)[1:])
    elif check == 'insecure_cookie':
        cookies = [c for c in response.headers.getlist('Set-Cookie') if c.startswith('SomeCookie=')]
        if not cookies:
            raise CannotSend('no cookie was set')
        hit = any('; Secure' not in c for c in cookies)
    else:
        raise ValueError(f'unknown check {check}')
    return hit


class _Recorder(logging.Handler):
    """Keep the text of every entry."""

    def __init__(self, entries):
        super().__init__()
        self.entries = entries

    def emit(self, record):
        self.entries.append(record.getMessage())


def observe(app, case, source, value, probe, check, request=None, errors=None):
    """Send value once; return (exploit observed, HTTP status, body).

    An exception the application did not catch is added to errors.
    """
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
    if errors is not None and hasattr(app, 'logger'):
        app.logger.disabled = True              # the errors are collected instead
    client = client_for(app)
    request = request or request_for(case, source, value)
    if 'cookie' in request:
        # The test client ignores a hand written Cookie header.
        client.set_cookie(*request.pop('cookie'))
    if check == 'listener':
        LISTENERS.reset()
    audit = logging.getLogger('benchmark.audit')
    recorder = _Recorder(called)
    try:
        if check == 'log':
            audit.addHandler(recorder)
        if check == 'weak_random':
            for f, original in originals.items():
                setattr(random, f,
                        lambda *a, _o=original, **k: called.append(1) or _o(*a, **k))
        with _collecting(errors):
            response = client.open(f'/benchmark/{case.group}/{case.name}', **request)
        if errors is not None and getattr(response, 'error', None):
            errors.append(response.error)
        body = response.get_data(as_text=True)
    finally:
        audit.removeHandler(recorder)
        for f, original in originals.items():
            setattr(random, f, original)

    # Over HTTP a request can run without the value. It counts if it succeeds all
    # the same, and as not sent otherwise.
    undelivered = getattr(response, 'undelivered', None)
    try:
        hit = _succeeded(client, source, probe, check, response, body, called, stored, marker)
    except CannotSend:
        if undelivered:
            raise NotDelivered(undelivered) from None
        raise
    if undelivered and not hit:
        raise NotDelivered(undelivered)
    if TRACE is not None:
        TRACE.append([response.status_code, bool(hit)])
    return hit, response.status_code, body


@contextlib.contextmanager
def _collecting(errors):
    """Add the exceptions Flask turns into an error answer to errors."""
    if errors is None:
        yield
        return

    def note(sender, exception, **extra):
        errors.append(f'{type(exception).__name__}: {exception}')

    with flask.got_request_exception.connected_to(note):
        yield


def prepare(case, library, categories, rule='pattern'):
    """The components' probe settings and the payload for one case."""
    sink = meta(library, 'sinks', case.sink, rule)
    source = meta(library, 'sources', case.source, rule)
    # A source may need its own payload; a payload the sink sets still wins.
    probe = {**categories[sink['category']]['probe'],
             **source.get('probe', {}).get(sink['category'], {}), **sink.get('probe', {})}
    # A flow that takes a safe sink's protection away may need another payload.
    if transforms(meta(library, 'flows', case.flow, rule)) & set(sink.get('undone_by', [])):
        probe.update(sink.get('undone_probe', {}))
    payload = delivered(source, substituted(probe['payload'], case))
    # Some flows cut characters off the end; give them something to cut.
    padding = meta(library, 'flows', case.flow, rule).get('probe_padding', '')
    if isinstance(payload, str):
        payload += padding
    probe['benign'] = filled(probe['benign']) + padding
    return sink, source, probe, payload


def attack_list(category, sink, probe):
    """Every value a safe case must withstand: attacks, then other shapes.

    A sink observed another way than its category has that check's attacks.
    """
    usual = category['probe']['check']
    listed = category.get('attacks', [])
    if probe['check'] != usual and listed:
        listed = category['attacks_by_check'][probe['check']]
    values = [*listed, *category.get('shapes', []), *sink.get('attacks', [])]
    return list({repr(value): value for value in values}.values())


def declared(sink, errors):
    """Is every one of these errors one the sink's header says it raises?"""
    raised = sink.get('raises', [])
    return bool(errors) and all(any(text in error for text in raised) for error in errors)


def unexplained(case, library, source, sink, probe, value, errors, rule):
    """Why the error this attack ended in may hide a success, or None.

    It does not if the source or the flow raised before the sink was reached,
    if the sink declares the error, or if the sink receives no client value.
    """
    if declared(sink, errors):
        return None
    reached = []
    app = recording_app(case, library, lambda *seen: reached.append(seen))
    observe(app, case, source, value, probe, None)
    if not reached:
        return None
    flow = meta(library, 'flows', case.flow, rule)
    if not (source['controllable'] and flow['taint'] == 'preserves'):
        try:
            sink_input(case, library, source, probe, value, rule)
            return None
        except NotObserved:
            pass
    return errors[0] if errors else 'an error answer'


def attack_that_works(app, case, library, categories, source, sink, probe, rule, tally=None):
    """Send a safe case every listed attack.

    Return (the one that works, those that ended in an error). One failing probe
    does not show that a case is safe. tally receives how many different values
    arrived and how many could not be sent.
    """
    if case.number == LEFT_OUT:
        raise CannotSend('this case is left out of the attacks')
    padding = meta(library, 'flows', case.flow, rule).get('probe_padding', '')
    failed = []
    first = prepare(case, library, categories, rule)[3]
    values = [first]
    for attack in attack_list(categories[sink['category']], sink, probe):
        value = delivered(source, substituted(attack, case))
        values.append(value + padding if padding and isinstance(value, str) else value)
    arrived, skipped = set(), 0
    for value in values:
        errors = []
        try:
            hit, status, _ = observe(app, case, source, value, probe, probe['check'],
                                     errors=errors)
        except CannotSend as refusal:
            # An error raised by a request without the value says nothing about it.
            if isinstance(refusal, NotDelivered) or not errors:
                skipped += 1                # not something this source can carry
                continue
            hit, status = False, 500
        arrived.add(repr(value))
        if tally is not None:
            tally.update(delivered=len(arrived), skipped=skipped)
        if hit:
            return value, []
        if errors or status >= 500:
            failed.append((value, errors))
    if tally is not None:
        tally.update(delivered=len(arrived), skipped=skipped)
    return None, failed


def doubt(case, library, source, sink, probe, failed, rule):
    """Name the first attack that ended in an error nothing explains, or ''."""
    for value, errors in failed:
        reason = unexplained(case, library, source, sink, probe, value, errors, rule)
        if reason:
            return f'the attack {value!r:.60} ends in {reason}'
    return ''


def witness_library():
    """The components, with the unsafe counterparts written for the attacks."""
    library = load_components()
    for name in (extra := load_components(WITNESSES)).names('sinks'):
        library.add(extra.get('sinks', name))
    return library


def attacks_to_witness(categories, library):
    """(category, check, attack) for every value that claims to be an attack."""
    wanted = {}
    for name, category in categories.items():
        usual = category['probe']['check']
        lists = {usual: list(category.get('attacks', [])), **category.get('attacks_by_check', {})}
        shapes = {repr(shape) for shape in category.get('shapes', [])}
        for sink_name in library.names('sinks'):
            sink = meta(library, 'sinks', sink_name, 'exploitability')
            if sink['category'] == name:
                lists[usual] = lists[usual] + [
                    value for value in sink.get('attacks', []) if repr(value) not in shapes]
        for check, values in lists.items():
            for value in values:
                wanted[name, check, repr(value)] = (name, check, value)
    return list(wanted.values())


def without_witness(wanted, library, categories):
    """What the attack lists fail to show, one line each.

    Attacks that succeed against no unsafe sink, so that they test nothing;
    sinks whose list holds fewer than six attacks that can work on what they
    read (kind); and corrected sinks whose own probe does not work.
    """
    params = {}
    for suite in ('extended', 'experimental'):
        for case in load_manifest(manifest_path(suite))[1]:
            params.setdefault(case.sink, case.params)
    counterparts, probes = {}, []
    for number, name in enumerate(library.names('sinks'), 90000):
        sink = meta(library, 'sinks', name, 'exploitability')
        if sink['safety'] != 'unsafe' or sink.get('framework'):
            continue
        case = Case(number=number, group=f"{sink['category']}-00", source='json_body_param',
                    flow='assign', sink=name, page='json_post',
                    params=params.get(name, {'sink0': '1000'}))
        _, source, probe, payload = prepare(case, library, categories, 'exploitability')
        other = (handler_app(case, library), case, source, probe)
        counterparts.setdefault((sink['category'], probe['check']), []).append(
            (sink.get('kind'), other))
        if library.get('sinks', name).meta['safety'] == 'safe':
            probes.append((name, payload, other))

    def works(value, app, case, source, probe):
        try:
            sent = delivered(source, substituted(value, case))
            return observe(app, case, source, sent, probe, probe['check'], errors=[])[0]
        except Exception:                       # this counterpart cannot be attacked so
            return False

    lines = [f'no unsafe sink falls to the attack {category} ({check}): {value!r}'
             for category, check, value in wanted
             if not any(works(value, *other)
                        for _, other in counterparts.get((category, check), []))]
    lines += [f'the probe of the corrected sink {name} does not work'
              for name, payload, other in probes if not works(payload, *other)]
    for name in library.names('sinks'):
        sink = meta(library, 'sinks', name, 'exploitability')
        if not sink.get('kind'):
            continue
        category = categories[sink['category']]
        checked = {**category['probe'], **sink.get('probe', {})}
        same = [other for kind, other in
                counterparts.get((sink['category'], checked['check']), []) if kind == sink['kind']]
        working = sum(any(works(value, *other) for other in same)
                      for value in attack_list(category, sink, checked))
        if working < VARIANTS:
            lines.append(f'{name} is sent only {working} attacks that work on {sink["kind"]}')
    return lines


def broken_safe_sinks(library, categories):
    """Sinks declared safe that an attack gets through when nothing is in its way.

    A case can be safe only because its source or flow is; the header of its sink
    has to hold without that help.
    """
    found = []
    for number, name in enumerate(library.names('sinks'), 91000):
        sink = meta(library, 'sinks', name, 'exploitability')
        if sink['safety'] != 'safe' or sink.get('framework'):
            continue
        for carrier in ('json_body_param', 'form'):
            case = Case(number=number, group=f"{sink['category']}-00", source=carrier,
                        flow='assign', sink=name, page='json_post', params={'sink0': '1000'})
            _, source, probe, _ = prepare(case, library, categories, 'exploitability')
            app = handler_app(case, library)
            for attack in attack_list(categories[sink['category']], sink, probe):
                errors, hit, status = [], False, 0
                try:
                    value = delivered(source, substituted(attack, case))
                    hit, status, _ = observe(app, case, source, value, probe, probe['check'],
                                             errors=errors)
                except CannotSend:
                    pass                    # nothing to judge, unless it also failed
                except Exception as error:
                    errors.append(f'{type(error).__name__}: {error}')
                if hit:
                    found.append(f'{name} ({carrier}): {attack!r}')
                    break
                if (errors or status >= 500) and not declared(sink, errors):
                    line = f'{name} ({carrier}): undeclared {(errors or ["error answer"])[0]}'
                    if line not in found:
                        found.append(line)
    return found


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


def verify(app, case, library, categories, rule='pattern', tally=None):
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
            worked, failed = attack_that_works(
                app, case, library, categories, source, sink, probe, rule, tally)
            if worked is not None:
                return 'contradicted', f'labelled safe, yet {worked!r} succeeds'[:240]
            # A failing probe only counts if a harmless request still works.
            problem, rejected = send_harmless(app, case, source, sink, probe)
            if sink.get('rejects_all'):
                if not problem:
                    return 'contradicted', 'declared to reject every input, accepts a harmless one'
                if rejected:
                    problem = ''            # as declared
            if not problem:
                problem = doubt(case, library, source, sink, probe, failed, rule)
                if problem:
                    return 'not verifiable', problem[:240]
            if problem:
                if not rejected or (source['controllable'] and flow['taint'] == 'preserves'):
                    return 'not verifiable', problem
                # The sink fails on what it gets. Is that ever the client value?
                problem += '; by its source and flow the client value never reaches the sink'
                try:
                    value = sink_input(case, library, source, probe, payload, rule)
                except Exception as error:
                    return 'not verifiable', f'{problem} (not observed: {error})'[:240]
                if unclear := doubt(case, library, source, sink, probe, failed, rule):
                    return 'not verifiable', unclear[:240]
                return 'confirmed', (f'{problem}: the sink receives {repr(value)[:80]} '
                                     'for all three values sent (attack, harmless, random)')
    except CannotSend as reason:
        return 'not verifiable', str(reason)
    except Exception as error:                  # reported, never swallowed
        return 'not verifiable', f'{type(error).__name__}: {error}'[:160]
    if hit == vulnerable:
        return 'confirmed', ''
    return 'contradicted', f'labelled {"vulnerable" if vulnerable else "safe"}, status {status}'


def examine(app, case, library, categories, rule='pattern', tally=None):
    """Return (outcome, detail, rejects): verify(), and whether every input is refused."""
    outcome, detail = verify(app, case, library, categories, rule, tally)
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
             report['not_reached_by_crawler']),
            ('fewer_than_six_variants', 'sent fewer than six variants',
             report.get('fewer_than_six_variants', []))):
        listed = set(expected.get(key) or ())
        problems += [f'{name} is {what} but not listed in expected.yaml'
                     for name in sorted(set(actual) - listed)]
        problems += [f'{name} is listed as {key}, which it no longer is'
                     for name in sorted(listed - set(actual))]
    for problem in problems:
        print('FAIL:', problem)
    return 1 if problems else 0


def differences(first, served):
    """{case: fields} in which the reports of the two modes differ."""
    one = {r['case']: r for r in first['cases']}
    other = {r['case']: r for r in served['cases']}
    found = {}
    for name in (one.keys() | other.keys()) - set(served['not_probed']):
        if name not in one or name not in other:
            found[name] = ['probed in one mode only']
        elif fields := [f for f in COMPARED if one[name].get(f) != other[name].get(f)]:
            found[name] = sorted(fields)
    return found


def http_gate(first, served, listed, few=None):
    """Fail on a contradiction, and on any difference not listed with its reason.

    listed is {case: {differs: [fields], reason: text}} and has to match exactly.
    """
    found, listed = differences(first, served), listed or {}
    problems = [f"{r['case']} is contradicted" for r in served['cases']
                if r['outcome'] == 'contradicted']
    for name in sorted(found.keys() | listed.keys()):
        entry = listed.get(name)
        if entry is None:
            problems.append(f"{name} differs over HTTP in {', '.join(found[name])}")
        elif sorted(entry.get('differs', [])) != found.get(name, []):
            problems.append(f"{name} is listed as differing in {entry.get('differs')}, "
                            f"and differs in {found.get(name, [])}")
        elif not str(entry.get('reason', '')).strip():
            problems.append(f'{name} is listed without a reason')
    if not served['cases']:
        problems.append('no case was probed over HTTP')
    problems += [f'{name} is sent fewer than six variants over HTTP'
                 for name in sorted(set(served['fewer_than_six_variants']) - set(few or ()))]
    for problem in problems:
        print('FAIL:', problem)
    return 1 if problems else 0


def run_suite(app, name, report_path, expected, first=None):
    """Probe one suite, write its report and return the gate's exit status.

    first is the report of the test-client run, when this one is over HTTP.
    """
    global TRACE
    library, categories = load_components(), load_categories()
    release, cases = load_manifest(manifest_path(name))
    rule = release.get('labelling', 'pattern')
    entries = crawler_entries(layout(release)['crawler'])
    results, rejecting, not_probed = [], [], []
    if TRANSPORT is not None:
        # Left out by name: nothing at all is sent to this case over HTTP.
        not_probed = [case.name for case in cases if case.name == LEFT_OUT_NAME]
        cases = [case for case in cases if case.name not in not_probed]
    for case in cases:
        tally, TRACE = {}, []
        outcome, detail, rejects = examine(app, case, library, categories, rule, tally)
        results.append(dict(case=case.name, source=case.source, flow=case.flow, sink=case.sink,
                            vulnerable=label(case, library, rule), outcome=outcome, detail=detail,
                            requests=TRACE, **tally))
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
        fewer_than_six_variants=[
            r['case'] for r in results if r.get('delivered', VARIANTS) < VARIANTS],
        not_probed=not_probed,
        cases=results)
    TRACE = None
    report_path.write_text(json.dumps(report, indent=1) + '\n')
    print(f'{name} suite:', json.dumps(report['totals']))
    print('components without a confirmed case:', report['unconfirmed_components'] or 'none')
    print('cases that are safe because every input is rejected:', len(rejecting))
    print('confirmed vulnerable cases the crawler entry cannot exercise:',
          len(report['not_reached_by_crawler']))
    for result in results:
        if result['outcome'] == 'contradicted':
            print(' contradicted:', result['case'], result['sink'], result['detail'])
    if first is None:
        return gate(report, expected)
    baseline = json.loads(first.read_text(encoding='utf-8'))
    found = differences(baseline, report)
    print(f'cases that differ from the test client: {len(found)}; not probed: '
          f"{', '.join(not_probed) or 'none'}")
    return http_gate(baseline, report, expected.get('http'),
                     expected.get('fewer_than_six_variants'))


def experimental_report(report_path):
    return report_path.with_name(f'{report_path.stem}-experimental.json')


def fastapi_report(report_path):
    return report_path.with_name(f'{report_path.stem}-fastapi.json')


def http_report(report_path):
    return report_path.with_name(f'{report_path.stem}-http.json')


def main_http(report_path, expected):
    """The three suites again, over HTTP, each compared with its first report."""
    global TRANSPORT
    from verify import asgi
    from app import app

    served_path = http_report(report_path)
    with loopback_only(), Transport() as TRANSPORT:
        try:
            status = run_suite(app, 'extended', served_path, expected, report_path)
            with Listeners() as listeners, probing(listeners):
                status |= run_suite(app, 'experimental', experimental_report(served_path),
                                    expected['experimental'], experimental_report(report_path))
            from app_fastapi import app as fastapi_app
            status |= run_suite(asgi.App(fastapi_app), 'fastapi', fastapi_report(served_path),
                                expected['fastapi'], fastapi_report(report_path))
        finally:
            TRANSPORT = None
    return status


def main():
    from verify import asgi

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=Path('/out/verification.json'))
    parser.add_argument('--http', action='store_true',
                        help='serve the apps on loopback and compare with --report')
    args = parser.parse_args()
    expected = load_expected()
    if args.http:
        return main_http(args.report, expected)
    from app import app

    status = run_suite(app, 'extended', args.report, expected)
    with Listeners() as listeners, loopback_only(), probing(listeners):
        status |= run_suite(app, 'experimental', experimental_report(args.report),
                            expected['experimental'])
        library, categories = witness_library(), load_categories()
        idle = without_witness(attacks_to_witness(categories, library), library, categories)
        for line in idle:
            print('FAIL:', line)
        status |= bool(idle)
        broken = broken_safe_sinks(library, categories)
        for line in broken:
            print('FAIL: an attack gets through the safe sink', line)
        status |= bool(broken)
        written = json.loads(args.report.read_text()) if args.report.exists() else {}
        written.update(attacks_without_witness=idle, safe_sinks_an_attack_gets_through=broken)
        args.report.write_text(json.dumps(written, indent=1) + '\n')
    from app_fastapi import app as fastapi_app
    with loopback_only():
        status |= run_suite(asgi.App(fastapi_app), 'fastapi', fastapi_report(args.report),
                            expected['fastapi'])
    return status


if __name__ == '__main__':
    sys.exit(main())
