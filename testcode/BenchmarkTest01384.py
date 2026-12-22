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

def _BenchmarkTest01384_relay(value):
	parts = {'input': value, 'other': 'unused'}
	return parts['input']


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01384', methods=['GET'])
	def BenchmarkTest01384_get():
		return BenchmarkTest01384_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01384', methods=['POST'])
	def BenchmarkTest01384_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01384")
		param = ""
		if values:
			param = values[0]

		bar = _BenchmarkTest01384_relay(param)

		import flask

		return flask.redirect(bar)

		return RESPONSE

