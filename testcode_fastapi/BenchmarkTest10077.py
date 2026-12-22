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


async def _BenchmarkTest10077_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10077_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10077_echo(value), _BenchmarkTest10077_echo('pearl'))
	return answers[1]


def init(app):

	@app.get('/benchmark/codeinj-00/BenchmarkTest10077', response_class=HTMLResponse)
	def BenchmarkTest10077_get(request: Request):
		response = FileResponse('templates/web/codeinj-00/BenchmarkTest10077.html')
		response.set_cookie('BenchmarkTest10077', '%27ECHOOO%27',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/codeinj-00/BenchmarkTest10077', response_class=HTMLResponse)
	def BenchmarkTest10077_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10077')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		bar = asyncio.run(_BenchmarkTest10077_collect(param))

		if not bar.startswith('\'') or not bar.endswith('\'') or '\'' in bar[1:-1]:
			RESPONSE += (
				"Eval argument must be a plain string literal."
			)
			return RESPONSE		

		try:
			RESPONSE += (
				eval(bar)
			)
		except:
			RESPONSE += (
				f'Error evaluating expression \'{escape_for_html(bar)}\''
			)

		return RESPONSE
