'''
OWASP Benchmark for Python v0.1

This file is part of the Open Web Application Security Project (OWASP) Benchmark Project.
For details, please see https://owasp.org/www-project-benchmark.

The OWASP Benchmark is free software: you can redistribute it and/or modify it under the terms
of the GNU General Public License as published by the Free Software Foundation, version 3.

The OWASP Benchmark is distributed in the hope that it will be useful, but WITHOUT ANY
WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR
PURPOSE. See the GNU General Public License for more details.

  Created: 2026

Run the real BenchmarkUtils crawler against the apps and compare what arrives
with the model of it in verify/probe.py.

Each suite is crawled twice: with the crawler file as generated, and with each
case's probe payload in place of its default. A recorder on 127.0.0.1:8443
keeps every request as it arrived and passes it to the app. For the confirmed
vulnerable cases the recorded request is then replayed to see whether it
succeeds.

The apps are deliberately exploitable. Only run this through crawl.sh, inside a
container without network access.
'''
import argparse
import json
import re
import socket
import ssl
import subprocess
import sys
import tempfile
import threading
import urllib.parse
from pathlib import Path
from xml.dom import minidom
from xml.sax.saxutils import quoteattr

sys.path.insert(0, str(Path.cwd()))

from generator.build import layout, load_categories, manifest_path      # noqa: E402
from generator.model import label, load_components, load_manifest       # noqa: E402
from verify import probe, served                                        # noqa: E402
from verify.asgi import CannotSend                                      # noqa: E402

PORT = 8443                             # the port the crawler files name
SUITES = ('extended', 'experimental', 'fastapi')
# -Dfile.encoding: without a locale Java would read and encode as ASCII.
CRAWLER = ['/opt/java/bin/java', '-Dfile.encoding=UTF-8', '-cp', '/opt/crawler/*',
           'org.owasp.benchmarkutils.tools.BenchmarkCrawler']
GAVE_UP = 'ERROR: Problem crawling'
# Headers each client writes on its own account.
OWN = ('host', 'user-agent', 'accept-encoding', 'connection', 'content-length')
# Characters XML 1.0 cannot carry, not even as references.
NOT_XML = re.compile('[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]')


def split(raw):
    """The request line, the header lines as (name, value) and the body."""
    head, _, body = raw.partition(b'\r\n\r\n')
    first, *lines = head.decode('latin-1').split('\r\n')
    headers = [(name, value.strip(' \t')) for name, _, value in
               (line.partition(':') for line in lines)]
    return first, headers, body


def meaning(raw):
    """What a request says, without what each client adds of its own.

    Text is read as latin-1, so that every byte stays apart from every other.
    """
    first, headers, body = split(raw)
    method, target = first.split(' ', 1)
    target = target.rsplit(' ', 1)[0]
    path, _, query = target.partition('?')

    def pairs(text):
        return urllib.parse.parse_qsl(text, keep_blank_values=True, encoding='latin-1')

    def values(wanted):
        return [value for name, value in headers if name.lower() == wanted]

    kind = values('content-type')
    text = body.decode('latin-1')
    if any('x-www-form-urlencoded' in value for value in kind):
        text = pairs(text)
    return {'method': method, 'path': path, 'query': pairs(query), 'content-type': kind,
            'headers': sorted((name, value) for name, value in headers
                              if name.lower() not in (*OWN, 'content-type', 'cookie')),
            'cookie': values('cookie'), 'body': text or ''}


def differing(model, real):
    """The parts in which two requests say different things."""
    one, other = meaning(model), meaning(real)
    for side in (one, other):
        side['body'] = side['body'] or ''       # no body, an empty body, an empty form
    return sorted(part for part in one if one[part] != other[part])


def without_kept_cookies(raw, own):
    """raw with only its first own Cookie headers.

    The crawler keeps the cookies an answer sets, and adds them after the ones
    of the entry to the requests that follow.
    """
    head, separator, body = raw.partition(b'\r\n\r\n')
    lines, seen = [], 0
    for line in head.split(b'\r\n'):
        if line.lower().startswith(b'cookie:'):
            seen += 1
            if seen > own:
                continue
        lines.append(line)
    return b'\r\n'.join(lines) + separator + body


def closing(raw):
    """raw asking for the connection to be closed after the answer."""
    return raw.replace(b'\r\nConnection: keep-alive\r\n', b'\r\nConnection: close\r\n', 1)


def crawler_xml(tests):
    """A crawler file of (name, URL, filled entry)."""
    def attribute(name, value):
        if NOT_XML.search(value):
            raise CannotSend('XML cannot carry this value to the crawler')
        return f' {name}={quoteattr(value)}'

    lines = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<benchmarkSuite testsuite="benchmark" version="crawl">']
    for name, url, entry in tests:
        lines.append(f'<benchmarkTest{attribute("URL", url)}{attribute("tcName", name)}'
                     f'{attribute("tcType", entry["tcType"])}>')
        lines += [f'<{kind}{attribute("name", key)}{attribute("value", value)}/>'
                  for kind in probe.PARAMETER_KINDS for key, value in entry[kind]]
        lines.append('</benchmarkTest>')
    return '\n'.join([*lines, '</benchmarkSuite>', ''])


def crawl_all(names, run):
    """Crawl every name; return (those that arrived, {name: why not}).

    run(names) crawls and returns (arrived, output). The crawler stops at a
    request it cannot build and still exits 0, so go on with the names after it.
    """
    received, failed, left = set(), {}, list(names)
    while left:
        arrived, output = run(left)
        received |= arrived
        if GAVE_UP not in output:
            if not received and not failed:
                raise RuntimeError(f'nothing arrived from the crawler:\n{output[-3000:]}')
            failed.update((name, 'sent nothing that arrived')
                          for name in left if name not in arrived)
            break
        stopped = next((i for i, name in enumerate(left) if name not in arrived), None)
        if stopped is None:
            break
        after = output.split(GAVE_UP, 1)[1]
        failed[left[stopped]] = next(
            (line.strip() for line in after.splitlines() if 'Exception' in line or 'Error' in line),
            'the crawler gave up')
        left = left[stopped + 1:]
    return received, failed


class LeftOut(Exception):
    """A request to the case nothing is sent to."""


def left_out(raw):
    """Is this request for case 657?"""
    line = raw.partition(b'\r\n')[0].decode('latin-1')
    return served.LEFT_OUT in urllib.parse.unquote(line)


class Replay(served.Client):
    """A client that sends a recorded request to the app, byte for byte."""

    def open(self, path, raw):
        if left_out(raw):
            raise LeftOut('nothing is sent to this case')
        method = raw.split(b' ', 1)[0].decode()
        return self._exchange(closing(raw), method, {}, None)


class Model(served.Client):
    """A client that returns the bytes of a request instead of sending it."""

    def __init__(self):
        server = argparse.Namespace(port=PORT)
        super().__init__(server, None)

    def _exchange(self, request, method, expected, segment):
        return request


def model_request(path, entry):
    """The bytes of the request the model makes of an entry."""
    client, request = Model(), probe.crawler_build(entry)
    if 'cookie' in request:
        client.set_cookie(*request.pop('cookie'))
    return client.open(path, **request)


class Replaying:
    """What probe.py takes for its transport, to send one recorded request."""

    def __init__(self, transport):
        self._transport = transport

    def client(self, app):
        return Replay(self._transport.client(app)._server, app)


class Recorder:
    """The TLS server the crawler talks to."""

    def __init__(self, directory):
        certificate, key = directory / 'certificate.pem', directory / 'key.pem'
        subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '1',
                        '-subj', '/CN=localhost', '-keyout', str(key), '-out', str(certificate)],
                       check=True, capture_output=True)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(certificate, key)
        self._context = context
        self._socket = socket.create_server(('127.0.0.1', PORT))
        self.left_out = []          # requests for case 657, over the whole run
        self.expect({}, None)
        threading.Thread(target=self._accept, daemon=True).start()

    def expect(self, paths, forward):
        """Record from now on the requests to paths ({path: name}); forward(raw) answers."""
        self.paths, self.forward = paths, forward
        self.requests, self.extra, self._location = {}, [], None

    def _accept(self):
        while True:
            connection, _ = self._socket.accept()
            threading.Thread(target=self._serve, args=(connection,), daemon=True).start()

    def _serve(self, connection):
        try:
            with self._context.wrap_socket(connection, server_side=True) as stream:
                reader = stream.makefile('rb')
                while raw := self._read(reader):
                    stream.sendall(self._answer(raw))
        except (ConnectionError, ssl.SSLError):
            pass                        # a request that was not recorded is reported as missing

    @staticmethod
    def _read(reader):
        head, length = b'', 0
        while line := reader.readline():
            head += line
            if line == b'\r\n':
                break
            if line.lower().startswith(b'content-length:'):
                length = int(line.split(b':', 1)[1])
        return head + reader.read(length) if head else b''

    def _answer(self, raw):
        if left_out(raw):
            self.left_out.append(raw.partition(b'\r\n')[0].decode('latin-1'))
            return b'HTTP/1.1 400 -\r\nContent-Length: 0\r\n\r\n'
        path = raw.split(b' ', 2)[1].decode('latin-1').partition('?')[0]
        name = self.paths.get(path)
        # A request for the Location just given follows a redirect.
        if name is None or path == self._location or name in self.requests:
            self.extra.append(raw.partition(b'\r\n')[0].decode('latin-1'))
        else:
            self.requests[name] = raw
        try:
            status, headers, body = self.forward(raw)
        except (CannotSend, served.NoAnswer):
            status, headers, body = 400, [], b''
        location = next((v for n, v in headers if n.lower() == 'location'), None)
        self._location = (urllib.parse.urlsplit(location).path
                          if location and 300 <= status < 400 else None)
        lines = [f'HTTP/1.1 {status} -'] + [
            f'{n}: {v}' for n, v in headers
            if n.lower() not in ('content-length', 'transfer-encoding', 'connection')]
        lines.append(f'Content-Length: {len(body)}')
        return '\r\n'.join([*lines, '', '']).encode('latin-1') + body


def forwarder(transport, app):
    def forward(raw):
        method = raw.split(b' ', 1)[0].decode()
        response = Replaying(transport).client(app).open('', raw)
        headers = list(response.headers._message.items())
        return response.status_code, headers, b'' if method == 'HEAD' else response.get_data()
    return forward


def crawl(recorder, transport, app, urls, entries, directory):
    """Crawl the entries; return (requests by name, {name: why not}, extra requests)."""
    paths = {urllib.parse.urlsplit(urls[name]).path: name for name in entries}
    requests, extra = {}, []

    def run(names):
        file = directory / 'crawl.xml'
        file.write_text(crawler_xml([(n, urls[n], entries[n]) for n in names]), encoding='utf-8')
        recorder.expect(paths, forwarder(transport, app))
        output = subprocess.run([*CRAWLER, '-f', str(file)], capture_output=True, text=True,
                                errors='replace', timeout=1800)
        requests.update(recorder.requests)
        extra.extend(recorder.extra)
        return set(recorder.requests), output.stdout + output.stderr

    failed = crawl_all(sorted(entries), run)[1] if entries else {}
    return requests, failed, extra


def received(requests):
    """What each case received, kept cookies included."""
    return {name: meaning(requests[name]) for name in sorted(requests)}


def compare(urls, entries, requests):
    """How the recorded requests differ from the model's.

    Cookies the crawler kept from earlier answers are counted apart: they depend
    on the order of the crawl, not on the entry.
    """
    found, examples, kept = {}, {}, 0
    for name in sorted(requests):
        path = urllib.parse.urlsplit(urls[name]).path
        alone = without_kept_cookies(requests[name], len(entries[name]['cookie']))
        kept += alone != requests[name]
        try:
            model = model_request(path, entries[name])
            parts = differing(model, alone)
        except CannotSend as reason:
            model, parts = None, [f'the model cannot send it: {reason}']
        for part in parts:
            found.setdefault(part, []).append(name)
            examples.setdefault(part, {
                'case': name, 'crawler': meaning(alone).get(part, ''),
                'model': meaning(model).get(part, '') if model else ''})
    return dict(differences=dict(sorted(found.items())), examples=examples,
                with_kept_cookies=kept)


def replayed(transport, app, case, source, sink_probe, payload, raw):
    """Does the recorded request do what the probe looks for?"""
    probe.TRANSPORT = Replaying(transport)
    try:
        return probe.observe(app, case, source, payload, sink_probe, sink_probe['check'],
                             request={'raw': raw})[0]
    except LeftOut:
        raise
    except Exception:                       # as reachable_by_crawler judges the model
        return False
    finally:
        probe.TRANSPORT = None


def crawl_suite(app, name, recorder, transport, directory):
    library, categories = load_components(), load_categories()
    release, cases = load_manifest(manifest_path(name))
    rule = release.get('labelling', 'pattern')
    path = layout(release)['crawler']
    cases = [case for case in cases if case.number != probe.LEFT_OUT]
    entries = probe.crawler_entries(path)
    entries = {case.name: entries[case.name] for case in cases}
    urls = {test.getAttribute('tcName'): test.getAttribute('URL') for test in
            minidom.parse(str(probe.REPO / path)).getElementsByTagName('benchmarkTest')}

    requests, failed, extra = crawl(recorder, transport, app, urls, entries, directory)
    shipped = dict(crawled=len(entries), arrived=len(requests), not_arrived=failed,
                   extra_requests=extra, **compare(urls, entries, requests),
                   received=received(requests))

    filled, unfilled = {}, {}
    prepared = {case.name: probe.prepare(case, library, categories, rule) for case in cases}
    for case in cases:
        try:
            entry = probe.crawler_fill(entries[case.name], case, prepared[case.name][3])
            crawler_xml([(case.name, urls[case.name], entry)])          # XML can carry it
            filled[case.name] = entry
        except CannotSend as reason:
            unfilled[case.name] = str(reason)
    requests, failed, extra = crawl(recorder, transport, app, urls, filled, directory)
    attack = dict(crawled=len(filled), arrived=len(requests), not_arrived=failed,
                  not_written=unfilled, extra_requests=extra,
                  **compare(urls, filled, requests), received=received(requests))

    model_missed, real_missed, kept_matters, judged = [], {}, [], 0
    for case in cases:
        if not label(case, library, rule):
            continue
        if probe.verify(app, case, library, categories, rule)[0] != 'confirmed':
            continue
        judged += 1
        _, source, sink_probe, payload = prepared[case.name]
        if not probe.reachable_by_crawler(app, case, library, categories,
                                          entries[case.name], rule):
            model_missed.append(case.name)
        if case.name not in requests:
            real_missed[case.name] = unfilled.get(case.name) or failed[case.name]
            continue
        recorded = requests[case.name]
        alone = without_kept_cookies(recorded, len(filled[case.name]['cookie']))
        hit = replayed(transport, app, case, source, sink_probe, payload, alone)
        if not hit:
            real_missed[case.name] = 'arrived, and the probe did not succeed'
        if alone != recorded and hit != replayed(
                transport, app, case, source, sink_probe, payload, recorded):
            kept_matters.append(case.name)
    return dict(shipped=shipped, attack=attack, judged=judged,
                model_not_reached=model_missed, real_not_reached=real_missed,
                outcome_changed_by_kept_cookies=kept_matters)


def problems(report, expected, refused=()):
    """One line for each way the real crawler differs from what is expected.

    refused are the request lines for case 657, which were not forwarded.
    """
    found = [f'a request for the left out case was not forwarded: {line}' for line in refused]
    for name, suite in report.items():
        section = expected if name == 'extended' else expected[name]
        listed = set(section.get('not_reached_by_crawler') or ())
        for run in ('shipped', 'attack'):
            found += [f'{name}, {run} file: {case} did not arrive: {why}'
                      for case, why in suite[run]['not_arrived'].items()]
            found += [f"{name}, {run} file: differs from the model in {part}: {', '.join(cases)}"
                      for part, cases in suite[run]['differences'].items()]
        unwritten = set(section.get('not_written_by_crawler') or ())
        missing = set(suite['attack']['not_written'])
        found += [f'{name}: {case} got no payload, and is not listed in expected.yaml'
                  for case in sorted(missing - unwritten)]
        found += [f'{name}: {case} is listed as not written, and got a payload'
                  for case in sorted(unwritten - missing)]
        found += [f'{name}: the outcome of {case} is changed by cookies the crawler kept'
                  for case in suite['outcome_changed_by_kept_cookies']]
        for what, actual in (('the real crawler', set(suite['real_not_reached'])),
                             ('the model', set(suite['model_not_reached']))):
            found += [f'{name}: {case} is not reached by {what}, and not listed in expected.yaml'
                      for case in sorted(actual - listed)]
            found += [f'{name}: {case} is listed as not reached, and {what} reaches it'
                      for case in sorted(listed - actual)]
    return found


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path, default=Path('/out/crawler.json'))
    args = parser.parse_args()
    from app import app
    from app_fastapi import app as fastapi_app
    from verify import asgi
    from verify.listeners import Listeners, loopback_only

    apps = {'extended': app, 'experimental': app, 'fastapi': asgi.App(fastapi_app)}
    report = {}
    with tempfile.TemporaryDirectory() as temporary, served.Transport() as transport:
        directory = Path(temporary)
        recorder = Recorder(directory)
        with loopback_only():
            for name in SUITES:
                if name == 'experimental':
                    with Listeners() as listeners, probe.probing(listeners):
                        report[name] = crawl_suite(
                            apps[name], name, recorder, transport, directory)
                else:
                    report[name] = crawl_suite(apps[name], name, recorder, transport, directory)
    args.report.write_text(json.dumps(report, indent=1) + '\n')
    for name, suite in report.items():
        for run in ('shipped', 'attack'):
            result = suite[run]
            print(f"{name}, {run} file: {result['arrived']} of {result['crawled']} arrived, "
                  f"{len(result['extra_requests'])} extra requests, "
                  f"{result['with_kept_cookies']} with a kept cookie")
            for part, cases in result['differences'].items():
                print(f'  differs from the model in {part}: {len(cases)} (first {cases[0]})')
        print(f"{name}: of {suite['judged']} confirmed vulnerable cases, not reached: "
              f"{len(suite['real_not_reached'])} by the crawler, "
              f"{len(suite['model_not_reached'])} by the model; outcome changed by kept "
              f"cookies: {len(suite['outcome_changed_by_kept_cookies'])}")
    found = problems(report, probe.load_expected(), recorder.left_out)
    for line in found:
        print('FAIL:', line)
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main())
