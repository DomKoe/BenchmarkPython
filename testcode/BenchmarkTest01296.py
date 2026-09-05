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

	@app.route('/benchmark/securecookie-00/BenchmarkTest01296', methods=['GET'])
	def BenchmarkTest01296_get():
		import flask
		request.headers.get('BenchmarkTest01296', '')  # read and discard
		flask.session['BenchmarkTest01296_flag'] = '0'
		return BenchmarkTest01296_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01296', methods=['POST'])
	def BenchmarkTest01296_post():
		RESPONSE = ""

		import flask
		flag = flask.session.get('BenchmarkTest01296_flag', '')
		secure = flag != '1'

		cookie = 'SomeCookie'
		value = 'session-token'

		RESPONSE = make_response(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.path,
			secure=secure,
			httponly=True)

		return RESPONSE

