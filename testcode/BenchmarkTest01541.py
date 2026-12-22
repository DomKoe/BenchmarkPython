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

	@app.route('/benchmark/redirect-00/BenchmarkTest01541', methods=['GET'])
	def BenchmarkTest01541_get():
		return BenchmarkTest01541_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01541', methods=['POST'])
	def BenchmarkTest01541_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01541', '')

		possible = "ABC"
		guess = possible[0]
		
		match guess:
			case 'A':
				bar = param
			case 'B':
				bar = 'bob'
			case 'C' | 'D':
				bar = param
			case _:
				bar = 'bob\'s your uncle'

		import flask

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

