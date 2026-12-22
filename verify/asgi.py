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

An ASGI application behind the parts of Flask's test client that verify/probe.py uses.

Requests go through Starlette's test client, in process. Values that a server or
browser would not deliver as they are raise CannotSend instead.
'''
import re
import urllib.parse

import httpx
from fastapi import FastAPI
from fastapi.testclient import TestClient

# What uvicorn's parser (h11) refuses in a header value. It hands on the other
# control characters; checked against it in tests/test_served.py.
CONTROL = re.compile(r'[\x00\x0a-\x0d]')


class CannotSend(Exception):
    """The value cannot reach the application this way."""


def _header(value):
    if CONTROL.search(value):
        raise CannotSend('a header value cannot contain control characters')
    try:
        return value.strip(' \t').encode('latin-1')      # as a server hands it on
    except UnicodeEncodeError:
        raise CannotSend('a header value cannot carry characters beyond latin-1') from None


def _segment(value):
    """value as the last part of a path, with every reserved character encoded."""
    if value in ('.', '..'):
        raise CannotSend('clients remove dot segments from a path')
    if '\n' in value:
        raise CannotSend('the path parameter does not match a line break')
    # Twice: unlike a server, Starlette's test client decodes a path two times.
    return urllib.parse.quote(urllib.parse.quote(value, safe=''), safe='')


class Headers:
    def __init__(self, headers):
        self._headers = headers

    def get(self, name, default=None):
        return self._headers.get(name, default)

    def getlist(self, name):
        return self._headers.get_list(name)


class Failed:
    """The answer of a server to a request whose handler raised."""
    status_code = 500

    def __init__(self, exception):
        self.error = f'{type(exception).__name__}: {exception}'
        self.headers = Headers(httpx.Headers())

    def get_data(self, as_text=False):
        return 'Internal Server Error' if as_text else b'Internal Server Error'


class Response:
    error = None

    def __init__(self, response):
        self.status_code = response.status_code
        self.headers = Headers(response.headers)
        self._response = response

    def get_data(self, as_text=False):
        return self._response.text if as_text else self._response.content


class Client:
    def __init__(self, app):
        # A redirect is not followed. An error is turned into an answer in open().
        self._client = TestClient(app, base_url='http://localhost', follow_redirects=False)
        self._cookies = []

    def set_cookie(self, name, value):
        self._cookies.append(f'{name}={value}')

    def open(self, path, method='GET', headers=None, query_string=None, data=None,
             json=None, content_type=None, path_value=None):
        if path_value is not None:
            path += '/' + _segment(path_value)
        if query_string:
            path += '?' + query_string
        sent = {name: _header(value) for name, value in (headers or {}).items()}
        if self._cookies:
            sent['cookie'] = _header('; '.join(self._cookies))
        body = {}
        if json is not None:
            body['json'] = json
        elif content_type == 'multipart/form-data':
            body['files'] = {name: (filename, stream.getvalue())
                             for name, (stream, filename) in data.items()}
        elif isinstance(data, bytes):
            body['content'] = data
            if content_type:
                sent['content-type'] = content_type.encode()
        elif data is not None:
            body['data'] = data
        try:
            return Response(self._client.request(method, path, headers=sent, **body))
        except Exception as error:
            return Failed(error)


class App:
    def __init__(self, app):
        self.app = app

    def test_client(self):
        return Client(self.app)


def application(init):
    """An application with only what init adds to it."""
    app = FastAPI(openapi_url=None)
    init(app)
    return App(app)
