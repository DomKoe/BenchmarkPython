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

def _BenchmarkTest01385_label(value):
	seen = [value]
	seen.append('fixed_label')
	return seen[-1]


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01385', methods=['GET'])
	def BenchmarkTest01385_get():
		return BenchmarkTest01385_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01385', methods=['POST'])
	def BenchmarkTest01385_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01385")
		param = ""
		if values:
			param = values[0]

		bar = _BenchmarkTest01385_label(param)

		import flask

		return flask.redirect(bar)

		return RESPONSE

