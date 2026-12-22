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

class _BenchmarkTest01539_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01539', methods=['GET'])
	def BenchmarkTest01539_get():
		return BenchmarkTest01539_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01539', methods=['POST'])
	def BenchmarkTest01539_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01539")
		if not param:
			param = ""

		holder = _BenchmarkTest01539_Holder(param)
		bar = holder.read()

		import flask

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

