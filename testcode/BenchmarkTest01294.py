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
'''

from flask import redirect, url_for, request, make_response, render_template
from helpers.utils import escape_for_html

def _should_be_secure(debug_header_value):
	return debug_header_value != '1'


def init(app):

	@app.route('/benchmark/securecookie-00/BenchmarkTest01294', methods=['GET'])
	def BenchmarkTest01294_get():
		return BenchmarkTest01294_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01294', methods=['POST'])
	def BenchmarkTest01294_post():
		RESPONSE = ""

		request.headers.get('BenchmarkTest01294', '')  # read and discard
		secure = _should_be_secure('0')

		cookie = 'SomeCookie'
		value = 'session-token'

		RESPONSE = make_response(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.path,
			secure=secure,
			httponly=True)

		return RESPONSE

