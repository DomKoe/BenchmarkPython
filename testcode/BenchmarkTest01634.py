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

	@app.route('/benchmark/weakrand-00/BenchmarkTest01634', methods=['GET'])
	def BenchmarkTest01634_get():
		return BenchmarkTest01634_post()

	@app.route('/benchmark/weakrand-00/BenchmarkTest01634', methods=['POST'])
	def BenchmarkTest01634_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01634")
		param = ""
		if values:
			param = values[0]

		TestParam = "This should never happen"
		if 'should' not in TestParam:
			bar = "Ifnot case passed"
		else:
			bar = param

		import uuid
		from helpers.utils import mysession

		num = 'BenchmarkTest01634'[13:]
		user = f'SafeUma{num}'
		cookie = f'rememberMe{num}'
		value = uuid.uuid4().hex

		if cookie in mysession and request.cookies.get(cookie) == mysession[cookie]:
			RESPONSE += (
				f'Welcome back: {user}<br/>'
			)
		else:
			mysession[cookie] = value
			RESPONSE += (
				f'{user} has been remembered with cookie:'
				f'{cookie} whose value is: {mysession[cookie]}<br/>'
			)

		return RESPONSE

