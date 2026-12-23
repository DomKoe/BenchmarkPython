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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05148', methods=['GET'])
	def BenchmarkTest05148_get():
		return BenchmarkTest05148_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05148', methods=['POST'])
	def BenchmarkTest05148_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest05148")
		param = ""
		if values:
			param = values[0]

		map81424 = {}
		map81424['keyA-81424'] = 'a-Value'
		map81424['keyB-81424'] = param
		map81424['keyC'] = 'another-Value'
		bar = map81424['keyB-81424']

		import helpers.audit

		helpers.audit.logger.info('Search: %r', bar)
		RESPONSE += 'Entry logged.'

		return RESPONSE

