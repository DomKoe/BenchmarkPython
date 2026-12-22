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

class _BenchmarkTest01515_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/trustbound-00/BenchmarkTest01515', methods=['GET'])
	def BenchmarkTest01515_get():
		response = make_response(render_template('web/trustbound-00/BenchmarkTest01515.html'))
		response.set_cookie('BenchmarkTest01515', 'my-user-id',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01515_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01515', methods=['POST'])
	def BenchmarkTest01515_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01515", "noCookieValueSupplied"))

		holder = _BenchmarkTest01515_Holder(param)
		bar = holder.read()

		import flask

		history = flask.session.get('history', [])
		history.append(bar)
		flask.session['history'] = history

		RESPONSE += (
			f'Items saved in session: {len(history)}'
		)

		return RESPONSE

