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

	@app.route('/benchmark/redirect-00/BenchmarkTest01622', methods=['GET'])
	def BenchmarkTest01622_get():
		return BenchmarkTest01622_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01622', methods=['POST'])
	def BenchmarkTest01622_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01622' in request.files:
			param = request.files['BenchmarkTest01622'].read().decode('utf-8')

		num = 106
		
		bar = "This_should_always_happen" if 7 * 18 + num > 200 else param

		import flask

		if not str(bar).startswith('https://google.com'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(str(bar))

		return RESPONSE

