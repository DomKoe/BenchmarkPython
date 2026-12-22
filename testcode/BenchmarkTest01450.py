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


async def _BenchmarkTest01450_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01450_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01450_echo(value), _BenchmarkTest01450_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/trustbound-00/BenchmarkTest01450', methods=['GET'])
	def BenchmarkTest01450_get():
		return BenchmarkTest01450_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01450', methods=['POST'])
	def BenchmarkTest01450_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01450")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01450_collect(param))

		import flask

		flask.session[bar] = '12345'

		RESPONSE += (
			f'Item: \'{escape_for_html(bar)}'
			'\' with value: 12345 saved in session.'
		)

		return RESPONSE

