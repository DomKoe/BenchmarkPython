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

	@app.route('/benchmark/ssti-00/BenchmarkTest05047', methods=['GET'])
	def BenchmarkTest05047_get():
		return BenchmarkTest05047_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05047', methods=['POST'])
	def BenchmarkTest05047_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05047")
		if not param:
			param = ""

		bar = param

		import jinja2

		try:
			RESPONSE += jinja2.Environment(autoescape=True).from_string('<p>Hello {{ value }}</p>').render(value=bar)
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

