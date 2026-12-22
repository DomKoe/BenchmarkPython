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

def _BenchmarkTest01381_relay(value):
	parts = {'input': value, 'other': 'unused'}
	return parts['input']


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01381', methods=['GET'])
	def BenchmarkTest01381_get():
		return BenchmarkTest01381_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01381', methods=['POST'])
	def BenchmarkTest01381_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01381")
		if not param:
			param = ""

		bar = _BenchmarkTest01381_relay(param)

		import yaml

		try:
			yobj = yaml.safe_load(bar)

			RESPONSE += (
				escape_for_html(yobj['text'])
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE

