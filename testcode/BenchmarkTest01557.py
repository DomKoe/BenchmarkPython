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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01557', methods=['GET'])
	def BenchmarkTest01557_get():
		return BenchmarkTest01557_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01557', methods=['POST'])
	def BenchmarkTest01557_post():
		RESPONSE = ""

		param = ""
		headers = request.headers.getlist("Referer")
		
		if headers:
			param = headers[0]

		bar = param + '_SafeStuff'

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

