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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05157', methods=['GET'])
	def BenchmarkTest05157_get():
		return BenchmarkTest05157_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05157', methods=['POST'])
	def BenchmarkTest05157_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05157")
		if not param:
			param = ""

		string56839 = 'help'
		string56839 += param
		string56839 += 'snapes on a plane'
		bar = string56839[4:-17]

		import helpers.audit

		entry = str(bar).encode('unicode_escape').decode('ascii')
		helpers.audit.logger.info('Search: %s', entry)
		RESPONSE += 'Entry logged.'

		return RESPONSE

