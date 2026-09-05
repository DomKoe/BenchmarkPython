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


def init(app):

	@app.route('/benchmark/securecookie-00/BenchmarkTest01299', methods=['GET'])
	def BenchmarkTest01299_get():
		return BenchmarkTest01299_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01299', methods=['POST'])
	def BenchmarkTest01299_post():
		RESPONSE = ""

		insecure_requested = request.headers.get('BenchmarkTest01299', '') == '1'

		set_cookie = 'SomeCookie=session-token; Path=/'
		if not insecure_requested:
			set_cookie += '; Secure'
		set_cookie += '; HttpOnly'

		RESPONSE = make_response(RESPONSE)
		RESPONSE.headers.add('Set-Cookie', set_cookie)

		return RESPONSE

