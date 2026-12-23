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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01640', methods=['GET'])
	def BenchmarkTest01640_get():
		return BenchmarkTest01640_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01640', methods=['POST'])
	def BenchmarkTest01640_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01640")
		if not param:
			param = ""

		string44602 = 'help'
		string44602 += param
		string44602 += 'snapes on a plane'
		bar = string44602[4:-17]

		import flask

		chosen = str(bar)
		if chosen in ('light', 'dark'):
			flask.session['theme'] = chosen

		RESPONSE += (
			'Theme request handled.'
		)

		return RESPONSE

