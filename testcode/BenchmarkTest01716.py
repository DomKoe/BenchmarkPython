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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01716', methods=['GET'])
	def BenchmarkTest01716_get():
		return BenchmarkTest01716_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01716', methods=['POST'])
	def BenchmarkTest01716_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01716")
		param = ""
		if values:
			param = values[0]

		pairs = [('a', 'safe'), ('b', param)]
		bar = [item for label, item in pairs if label == 'a'][0]

		import flask

		flask.session[bar] = '1000'

		RESPONSE += (
			f'Item: \'{escape_for_html(bar)}'
			'\' with value: 1000 saved in session.'
		)

		return RESPONSE

