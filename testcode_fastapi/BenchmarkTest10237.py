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


async def _BenchmarkTest10237_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10237_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10237_echo(value), _BenchmarkTest10237_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/weakrand-00/BenchmarkTest10237', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10237_post(request: Request, values: list[str] = Form([], alias='BenchmarkTest10237')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest10237_collect(param))

		import random
		from helpers.utils import mysession

		num = 'BenchmarkTest10237'[13:]
		user = f'Randall{num}'
		cookie = f'rememberMe{num}'
		value = str(random.random())[2:]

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
