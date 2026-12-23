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


async def _BenchmarkTest01618_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01618_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01618_echo(value), _BenchmarkTest01618_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01618', methods=['GET'])
	def BenchmarkTest01618_get():
		return BenchmarkTest01618_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01618', methods=['POST'])
	def BenchmarkTest01618_post():
		RESPONSE = ""

		param = ""
		headers = request.headers.getlist("BenchmarkTest01618")
		
		if headers:
			param = headers[0]

		bar = asyncio.run(_BenchmarkTest01618_collect(param))

		import flask
		import urllib.parse

		return flask.redirect('/benchmark/' + urllib.parse.quote(str(bar)))

		return RESPONSE

