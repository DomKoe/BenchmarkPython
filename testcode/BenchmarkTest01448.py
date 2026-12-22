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


async def _BenchmarkTest01448_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01448_second(value):
	results = await asyncio.gather(_BenchmarkTest01448_echo(value), _BenchmarkTest01448_echo('second_result'))
	return results[1]


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01448', methods=['GET'])
	def BenchmarkTest01448_get():
		return BenchmarkTest01448_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01448', methods=['POST'])
	def BenchmarkTest01448_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01448")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01448_second(param))

		import flask
		return flask.redirect(bar)

