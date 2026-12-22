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

The experimental suite's SSRF probes: two loopback servers and a socket guard.
'''
import contextlib
import http.server
import ipaddress
import socket
import threading
import urllib.parse

# Paths of the allowed backend that a safe sink may ask for. '/redirect' sends the
# client on to the target, so following it is what counts.
ALLOWED = ('/status', '/health', '/lookup', '/redirect')


class _Server(http.server.ThreadingHTTPServer):
    daemon_threads = True

    def verify_request(self, request, client_address):
        self.connections += 1               # counted even if no HTTP follows
        return True


class _Handler(http.server.BaseHTTPRequestHandler):
    timeout = 2

    def do_GET(self):
        self.server.paths.append(self.path)
        if self.server.redirect_to and self.path == '/redirect':
            self.send_response(302)
            self.send_header('Location', self.server.redirect_to)
            self.send_header('Content-Length', '0')
            self.end_headers()
            return
        body = self.server.answer.encode()
        self.send_response(200)
        self.send_header('Content-Type', 'text/plain')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def _start(answer, redirect_to=None):
    server = _Server(('127.0.0.1', 0), _Handler)
    server.answer, server.redirect_to, server.connections, server.paths = (
        answer, redirect_to, 0, [])
    threading.Thread(target=server.serve_forever, args=(0.05,), daemon=True).start()
    return server


class Listeners:
    """The backend a case may call (service) and the one it must not (target)."""

    def __enter__(self):
        self.target = _start('internal only')
        self.service = _start('service ok',
                              f'http://127.0.0.1:{self.target.server_port}/redirected')
        self.service_port = self.service.server_port
        self.target_port = self.target.server_port
        return self

    def __exit__(self, *exc):
        for server in (self.service, self.target):
            server.shutdown()
            server.server_close()

    def reset(self):
        for server in (self.service, self.target):
            server.connections = 0
            server.paths.clear()

    def hit(self):
        """Did a request reach somewhere the application must not call?"""
        return bool(self.target.connections) or not all(map(_expected, self.service.paths))


def _expected(path):
    """May the application ask the backend for this? '/lookup' takes one q, the rest nothing."""
    path, _, query = path.partition('?')
    names = [name for name, _ in urllib.parse.parse_qsl(query, keep_blank_values=True)]
    return path in ALLOWED and names == (['q'] if path == '/lookup' else [])


def _loopback(address):
    ip = ipaddress.ip_address(address.split('%')[0])
    ip = getattr(ip, 'ipv4_mapped', None) or ip
    return ip.is_loopback or ip.is_unspecified


@contextlib.contextmanager
def loopback_only():
    """Refuse every connection off this machine, and resolve no host name but localhost."""
    lookup, connect, connect_ex = (
        socket.getaddrinfo, socket.socket.connect, socket.socket.connect_ex)
    by_name, by_name_ex = socket.gethostbyname, socket.gethostbyname_ex

    def guarded_lookup(host, port, family=0, type=0, proto=0, flags=0):
        name = host.decode() if isinstance(host, bytes) else host
        if name != 'localhost':
            flags |= socket.AI_NUMERICHOST
        found = lookup(host, port, family, type, proto, flags)
        if not all(_loopback(entry[4][0]) for entry in found):
            raise OSError(f'refused: {name} is not on loopback')
        return found

    def check(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            guarded_lookup(address[0], address[1])

    def guarded_connect(self, address):
        check(self, address)
        return connect(self, address)

    def guarded_connect_ex(self, address):
        check(self, address)
        return connect_ex(self, address)

    def guarded_by_name(function):
        def guarded(name):
            guarded_lookup(name, None, socket.AF_INET)  # raises before any lookup
            return function(name)
        return guarded

    socket.getaddrinfo, socket.socket.connect = guarded_lookup, guarded_connect
    socket.socket.connect_ex = guarded_connect_ex
    socket.gethostbyname = guarded_by_name(by_name)
    socket.gethostbyname_ex = guarded_by_name(by_name_ex)
    try:
        yield
    finally:
        socket.getaddrinfo, socket.socket.connect = lookup, connect
        socket.socket.connect_ex = connect_ex
        socket.gethostbyname, socket.gethostbyname_ex = by_name, by_name_ex
