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

	@app.route('/benchmark/redirect-00/BenchmarkTest01538', methods=['GET'])
	def BenchmarkTest01538_get():
		return BenchmarkTest01538_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01538', methods=['POST'])
	def BenchmarkTest01538_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01538")
		if not param:
			param = ""

		bar = param

		import flask

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

