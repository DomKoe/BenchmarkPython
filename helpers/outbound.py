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

Where the SSRF cases' allowed backend is, and a way to call it that follows no
redirect and uses no proxy. The backend is not part of the application: set
BENCHMARK_SERVICE_PORT to one you run on loopback.
'''
import os
import urllib.request


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


direct = urllib.request.build_opener(urllib.request.ProxyHandler({}), _NoRedirect())


def use_port(port):
    global PORT, NETLOC, SERVICE
    PORT, NETLOC = port, f'127.0.0.1:{port}'
    SERVICE = f'http://{NETLOC}'


use_port(int(os.environ.get('BENCHMARK_SERVICE_PORT', '5000')))
