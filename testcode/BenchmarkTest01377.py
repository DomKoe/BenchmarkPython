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

def _BenchmarkTest01377_label(value):
	seen = [value]
	seen.append('fixed_label')
	return seen[-1]


def init(app):

	@app.route('/benchmark/codeinj-00/BenchmarkTest01377', methods=['GET'])
	def BenchmarkTest01377_get():
		return BenchmarkTest01377_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01377', methods=['POST'])
	def BenchmarkTest01377_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01377")
		if not param:
			param = ""

		bar = _BenchmarkTest01377_label(param)

		try:
			RESPONSE += (
				eval(bar)
			)
		except:
			RESPONSE += (
				f'Error evaluating expression \'{escape_for_html(bar)}\''
			)

		return RESPONSE

