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

	@app.route('/benchmark/xss-00/BenchmarkTest01734', methods=['GET'])
	def BenchmarkTest01734_get():
		return BenchmarkTest01734_post()

	@app.route('/benchmark/xss-00/BenchmarkTest01734', methods=['POST'])
	def BenchmarkTest01734_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01734")
		param = ""
		if values:
			param = values[0]

		tmp = param.encode('utf-8').hex()
		bar = bytes.fromhex(tmp).decode('utf-8')

		RESPONSE += (
			'The value of the bar parameter is now in a custom header.'
		)

		RESPONSE = make_response((RESPONSE, {'yourBenchmarkTest01734': bar}))
		

		return RESPONSE

