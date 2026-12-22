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

from typing import Any

from fastapi import Body, Cookie, File, Form, Header, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from helpers.utils import escape_for_html

import asyncio


async def _BenchmarkTest10278_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10278_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10278_echo(value), _BenchmarkTest10278_echo('pearl'))
	return answers[0]


def init(app):

	@app.get('/benchmark/securecookie-00/BenchmarkTest10278', response_class=HTMLResponse)
	def BenchmarkTest10278_get(request: Request):
		response = FileResponse('templates/web/securecookie-00/BenchmarkTest10278.html')
		response.set_cookie('BenchmarkTest10278', 'whatever',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/securecookie-00/BenchmarkTest10278', response_class=HTMLResponse)
	def BenchmarkTest10278_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10278')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		bar = asyncio.run(_BenchmarkTest10278_collect(param))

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

		RESPONSE = HTMLResponse(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.url.path,
			secure=True,
			httponly=True)

		return RESPONSE
