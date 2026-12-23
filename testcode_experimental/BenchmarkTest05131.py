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

class _BenchmarkTest05131_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/loginjection-00/BenchmarkTest05131', methods=['GET'])
	def BenchmarkTest05131_get():
		response = make_response(render_template('web/loginjection-00/BenchmarkTest05131.html'))
		response.set_cookie('BenchmarkTest05131', 'User01',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05131_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05131', methods=['POST'])
	def BenchmarkTest05131_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05131", "noCookieValueSupplied"))

		holder = _BenchmarkTest05131_Holder(param)
		bar = holder.read()

		import helpers.audit

		helpers.audit.logger.info('Search: %s', bar)
		RESPONSE += 'Entry logged.'

		return RESPONSE

