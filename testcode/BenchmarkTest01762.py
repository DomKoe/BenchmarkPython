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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01762', methods=['GET'])
	def BenchmarkTest01762_get():
		return BenchmarkTest01762_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01762', methods=['POST'])
	def BenchmarkTest01762_post():
		RESPONSE = ""

		param = ""
		for name, value in request.headers:
			if name.lower() == "benchmarktest01762":
				param = value
				break

		num = 86
		
		if 7 * 42 - num > 200:
			bar = 'This_should_always_happen'
		else:
			bar = param

		import flask

		flask.session[bar] = '1000'

		RESPONSE += (
			f'Item: \'{escape_for_html(bar)}'
			'\' with value: 1000 saved in session.'
		)

		return RESPONSE

