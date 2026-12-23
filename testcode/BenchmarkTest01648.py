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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01648', methods=['GET'])
	def BenchmarkTest01648_get():
		return BenchmarkTest01648_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01648', methods=['POST'])
	def BenchmarkTest01648_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01648', '')

		string27275 = ''
		data12 = ''
		copy = string27275
		string27275 = ''
		string27275 += param
		copy += 'SomeOKString'
		bar = copy

		import flask

		flask.session.update(profile={'nickname': bar})

		RESPONSE += (
			'Profile saved in session.'
		)

		return RESPONSE

