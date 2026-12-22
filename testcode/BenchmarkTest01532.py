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


async def _BenchmarkTest01532_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01532_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01532_echo(value), _BenchmarkTest01532_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/securecookie-00/BenchmarkTest01532', methods=['GET'])
	def BenchmarkTest01532_get():
		response = make_response(render_template('web/securecookie-00/BenchmarkTest01532.html'))
		response.set_cookie('BenchmarkTest01532', 'whatever',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01532_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01532', methods=['POST'])
	def BenchmarkTest01532_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01532", "noCookieValueSupplied"))

		bar = asyncio.run(_BenchmarkTest01532_collect(param))

		from flask import make_response
		import io
		import helpers.utils

		input = ''
		if isinstance(bar, str):
			input = bar.encode('utf-8')
		elif isinstance(bar, io.IOBase):
			input = bar.read(1000)

		cookie = 'SomeCookie'
		value = input.decode('utf-8')

		RESPONSE += (
			f'Created cookie: \'{cookie}\' with value \'{helpers.utils.escape_for_html(value)}\' and secure flag set to false.'
		)

		RESPONSE = make_response(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.path,
			secure=True,
			httponly=True)

		return RESPONSE

