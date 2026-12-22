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

The apps behind a real server on 127.0.0.1, with the parts of Flask's test client
that verify/probe.py uses, for probe.py --http.

Flask is served by werkzeug as app.run() serves it, FastAPI by uvicorn on h11.
The server runs in a thread of this process, so that what the probes observe in
the process stays observable. Debug is off. The apps are deliberately
exploitable: only verify/run.sh, in a container without network access, should
serve them.

Request bytes are written by hand. What arrives is up to the server. Refused here
is only what would make a different request (a line break, a second
Content-Length or Cookie header) and, as the test client does, a path value that
is a dot segment.

A client sends one probe. Unlike the test client, it never sends a cookie the
server set back to the server; it only reads the session from it.
'''
import asyncio
import contextlib
import http.client
import io
import json as jsonlib
import logging
import socket
import threading
import urllib.parse

from werkzeug.serving import make_server

from verify import asgi
from verify.asgi import CannotSend

# Nothing is ever sent to this case; see verify/probe.py.
LEFT_OUT = 'BenchmarkTest00657'
BOUNDARY = 'benchmark-verify-boundary'
TIMEOUT = 60


class NotDelivered(CannotSend):
    """A request without success whose value did not get to the handler."""


class NoAnswer(Exception):
    """The server closed the connection, or sent nothing that can be read."""


def _bytes(text):
    if '\r' in text or '\n' in text:
        raise CannotSend('a request line or header cannot contain a line break')
    try:
        return text.encode('latin-1')
    except UnicodeEncodeError:
        raise CannotSend('a header value cannot carry characters beyond latin-1') from None


class Headers:
    def __init__(self, message):
        self._message = message

    def get(self, name, default=None):
        found = self._message.get_all(name)
        return ', '.join(found) if found else default

    def getlist(self, name):
        return self._message.get_all(name) or []


class Response:
    def __init__(self, status, headers, body, error, undelivered):
        self.status_code, self.headers = status, Headers(headers)
        self._body, self.error = body, error
        self.undelivered = undelivered      # why the handler lacks the value, or None

    def get_data(self, as_text=False):
        return self._body.decode('utf-8', 'replace') if as_text else self._body


class _Server:
    """A server pointed at the app of the client in use, and what it saw of a request."""

    def reset(self, app, headers, segment):
        """Expect these headers, and this last part of the path, to arrive."""
        self.app, self.headers, self.segment = app, headers, segment
        self.reached, self.error, self.missing = False, None, None


class _Flask(_Server):
    """One werkzeug server, as app.run() makes it."""

    def __init__(self):
        self.reset(None, {}, None)
        logging.getLogger('werkzeug').disabled = True
        self.server = make_server('127.0.0.1', 0, self, threaded=True)
        self.port = self.server.server_port
        self.thread = threading.Thread(target=self.server.serve_forever, args=(0.05,),
                                       daemon=True)
        self.thread.start()

    def __call__(self, environ, start_response):
        self.reached = True
        # werkzeug drops a name with '_', removes leading blanks and joins the
        # values of names it cannot tell apart.
        if any('_' in name or environ.get('HTTP_' + name.upper().replace('-', '_'))
               != value.lstrip(' \t') for name, value in self.headers.items()):
            self.missing = 'header'
        return self.app(environ, start_response)

    def close(self):
        self.server.shutdown()
        self.thread.join()
        self.server.server_close()


class _Asgi(_Server):
    """One uvicorn server."""

    def __init__(self):
        import uvicorn                  # only the verify image and development have it

        self.reset(None, {}, None)
        sock = socket.socket()
        sock.bind(('127.0.0.1', 0))
        self.port = sock.getsockname()[1]
        self.server = uvicorn.Server(uvicorn.Config(
            self._dispatch, http='h11', ws='none', lifespan='off', interface='asgi3',
            access_log=False, log_level='critical'))
        started = threading.Event()

        async def serve():
            task = asyncio.ensure_future(self.server.serve(sockets=[sock]))
            while not (self.server.started or task.done()):
                await asyncio.sleep(0.005)
            started.set()
            await task

        self.thread = threading.Thread(target=asyncio.run, args=(serve(),), daemon=True)
        self.thread.start()
        if not (started.wait(TIMEOUT) and self.server.started):
            raise RuntimeError('uvicorn did not start')

    async def _dispatch(self, scope, receive, send):
        self.reached = True
        sent = set(scope['headers'])
        held = []

        async def hold(message):
            held.append(message)

        # Starlette answers 500 before it raises. The answer is held back until
        # the application is done, so that the client also finds the exception.
        try:
            await self.app(scope, receive, hold)
        except Exception as error:              # handed to the client, not swallowed
            self.error = f'{type(error).__name__}: {error}'
        if any((name.lower().encode('latin-1'), value.strip(' \t').encode('latin-1')) not in sent
               for name, value in self.headers.items()):
            self.missing = 'header'
        # The router leaves in the scope what the route it chose was given.
        elif self.segment is not None and self.segment not in scope.get('path_params', {}).values():
            self.missing = 'path'
        if not held:
            held = [{'type': 'http.response.start', 'status': 500, 'headers': []},
                    {'type': 'http.response.body', 'body': b''}]
        for message in held:
            await send(message)

    def close(self):
        self.server.should_exit = True
        self.thread.join()


class Client:
    def __init__(self, server, app):
        self._server, self._app = server, app
        self._cookies, self._received = [], []

    def set_cookie(self, name, value):
        self._cookies.append((name, value))

    @contextlib.contextmanager
    def session_transaction(self):
        """The Flask session, read from the cookie this client holds."""
        jar = dict(self._cookies)
        for header in self._received:
            name, _, value = header.split(';')[0].partition('=')
            jar[name] = value
        name = self._app.config['SESSION_COOKIE_NAME']
        serializer = self._app.session_interface.get_signing_serializer(self._app)
        yield serializer.loads(jar[name]) if jar.get(name) else {}

    def open(self, path, method='GET', headers=None, query_string=None, data=None,
             json=None, content_type=None, path_value=None):
        if LEFT_OUT in path:
            raise CannotSend('this case is left out: nothing is sent to it')
        if path_value in ('.', '..'):
            raise CannotSend('clients remove dot segments from a path')
        if path_value is not None:
            path += '/' + urllib.parse.quote(path_value, safe='')
        if query_string:
            path += '?' + query_string
        body, kind = None, None
        if json is not None:
            body, kind = jsonlib.dumps(json).encode(), 'application/json'
        elif content_type == 'multipart/form-data':
            body, kind = _multipart(data), f'multipart/form-data; boundary={BOUNDARY}'
        elif isinstance(data, bytes):
            body, kind = data, content_type
        elif data is not None:
            body = urllib.parse.urlencode(data).encode()
            kind = 'application/x-www-form-urlencoded'

        own = dict(headers or {})
        given = {name.lower() for name in own}
        if 'content-length' in given or ('cookie' in given and self._cookies):
            raise CannotSend('the client writes Content-Length and Cookie itself')
        lines = [(name, value) for name, value in (
            ('Host', f'localhost:{self._server.port}'), ('User-Agent', 'benchmark-verify'),
            ('Connection', 'close'), ('Content-Type', kind)) if value and name.lower() not in given]
        lines += own.items()
        if self._cookies:
            lines.append(('Cookie', '; '.join(f'{n}={v}' for n, v in self._cookies)))
        if body is not None or method != 'GET':
            lines.append(('Content-Length', str(len(body or b''))))
        request = b''.join(
            [_bytes(method), b' ', _bytes(path), b' HTTP/1.1\r\n']
            + [_bytes(name) + b': ' + _bytes(value) + b'\r\n' for name, value in lines]
            + [b'\r\n', body or b''])
        expected = {name: value for name, value in own.items() if name.lower() != 'content-type'}
        return self._exchange(request, method, expected, path_value)

    def _exchange(self, request, method, expected, segment):
        server = self._server
        server.reset(self._app_callable(), expected, segment)
        with socket.create_connection(('127.0.0.1', server.port), timeout=TIMEOUT) as sock:
            # A server may answer and close before it has read everything.
            with contextlib.suppress(BrokenPipeError, ConnectionResetError):
                sock.sendall(request)
            response = http.client.HTTPResponse(sock, method=method)
            try:
                response.begin()
                body = response.read()
            except (http.client.HTTPException, ConnectionError) as error:
                raise NoAnswer(f'{type(error).__name__}: {error}') from error
        if not server.reached:
            raise CannotSend(f'the server refused the request ({response.status})')
        undelivered = server.missing and {
            'header': 'the server does not hand this header to the application',
            'path': 'no route receives this path value'}[server.missing]
        self._received += response.headers.get_all('Set-Cookie') or []
        return Response(response.status, response.headers, body, server.error, undelivered)

    def _app_callable(self):
        return self._app.app if isinstance(self._app, asgi.App) else self._app


def _multipart(data):
    """A multipart body of files, as a browser writes one."""
    parts = []
    for name, (stream, filename) in data.items():
        parts.append(
            f'--{BOUNDARY}\r\nContent-Disposition: form-data; name="{name}"; '
            f'filename="{filename}"\r\nContent-Type: text/plain\r\n\r\n'.encode()
            + (stream.getvalue() if isinstance(stream, io.BytesIO) else stream.read()) + b'\r\n')
    return b''.join(parts) + f'--{BOUNDARY}--\r\n'.encode()


class Transport:
    """The servers of one run, each started when a client first needs it."""

    def __init__(self):
        self._servers = {}

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        for server in self._servers.values():
            server.close()
        self._servers.clear()

    def client(self, app):
        kind = _Asgi if isinstance(app, asgi.App) else _Flask
        if kind not in self._servers:
            self._servers[kind] = kind()
        return Client(self._servers[kind], app)
