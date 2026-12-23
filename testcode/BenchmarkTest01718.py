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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01718', methods=['GET'])
	def BenchmarkTest01718_get():
		return BenchmarkTest01718_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01718', methods=['POST'])
	def BenchmarkTest01718_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01718")
		if not param:
			param = ""

		def passthrough(function):
			def wrapped(*args):
				return function(*args)
			return wrapped
		
		@passthrough
		def read(value):
			return value
		
		bar = read(param)

		import subprocess
		import helpers.utils

		if ';' in str(bar):
			RESPONSE += (
				'Invalid input.'
			)
			return RESPONSE

		try:
			proc = subprocess.run(f'echo {bar}', shell=True, capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

