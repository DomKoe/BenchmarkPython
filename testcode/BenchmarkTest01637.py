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

import asyncio


async def _BenchmarkTest01637_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01637_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01637_echo(value), _BenchmarkTest01637_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/weakrand-00/BenchmarkTest01637', methods=['GET'])
	def BenchmarkTest01637_get():
		return BenchmarkTest01637_post()

	@app.route('/benchmark/weakrand-00/BenchmarkTest01637', methods=['POST'])
	def BenchmarkTest01637_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01637")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01637_collect(param))

		import random
		import string
		from helpers.utils import mysession

		num = 'BenchmarkTest01637'[13:]
		user = f'Ines{num}'
		cookie = f'rememberMe{num}'
		value = ''.join(random.choices(string.ascii_letters + string.digits, k=32))

		if cookie in mysession and request.cookies.get(cookie) == mysession[cookie]:
			RESPONSE += (
				f'Welcome back: {user}<br/>'
			)
		else:
			mysession[cookie] = value
			RESPONSE += (
				f'{user} has been remembered with cookie: '
				f'{cookie} whose value is: {mysession[cookie]}<br/>'
			)

		return RESPONSE

