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

	@app.route('/benchmark/redirect-00/BenchmarkTest01540', methods=['GET'])
	def BenchmarkTest01540_get():
		return BenchmarkTest01540_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01540', methods=['POST'])
	def BenchmarkTest01540_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01540")
		if not param:
			param = ""

		map65213 = {}
		map65213['keyA-65213'] = 'a-Value'
		map65213['keyB-65213'] = param
		map65213['keyC'] = 'another-Value'
		bar = map65213['keyB-65213']

		import flask

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

