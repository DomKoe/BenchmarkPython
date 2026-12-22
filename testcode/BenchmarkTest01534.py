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

def _BenchmarkTest01534_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/securecookie-00/BenchmarkTest01534', methods=['GET'])
	def BenchmarkTest01534_get():
		return BenchmarkTest01534_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01534', methods=['POST'])
	def BenchmarkTest01534_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest01534")
		if not param:
		    param = ""

		bar = _BenchmarkTest01534_prepare(param)

		from flask import make_response
		import io
		import helpers.utils

		input = ''
		if isinstance(bar, str):
			input = bar.encode('utf-8')
		elif isinstance(bar, io.IOBase):
			input = bar.read(1000)

		cookie = 'SomeCookie'
		value = input.decode('utf-8')

		RESPONSE += (
			f'Created cookie: \'{cookie}\' with value \'{helpers.utils.escape_for_html(value)}\' and secure flag set to false.'
		)

		RESPONSE = make_response(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.path,
			secure=True,
			httponly=True)

		return RESPONSE

