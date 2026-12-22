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

class _BenchmarkTest01399_Holder:
	def __init__(self, value):
		self.value = value
		self.fallback = 'stored_default'

	def read(self):
		return self.value


def init(app):

	@app.route('/benchmark/codeinj-00/BenchmarkTest01399', methods=['GET'])
	def BenchmarkTest01399_get():
		return BenchmarkTest01399_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01399', methods=['POST'])
	def BenchmarkTest01399_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01399")
		if not param:
			param = ""

		holder = _BenchmarkTest01399_Holder(param)
		bar = holder.read()

		if not bar.startswith('\'') or not bar.endswith('\'') or '\'' in bar[1:-1]:
			RESPONSE += (
				"Exec argument must be a plain string literal."
			)
			return RESPONSE

		try:
			exec(bar)
		except:
			RESPONSE += (
				f'Error executing statement \'{escape_for_html(bar)}\''
			)

		return RESPONSE

