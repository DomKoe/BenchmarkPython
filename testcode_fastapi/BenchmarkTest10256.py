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


async def _BenchmarkTest10256_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10256_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10256_echo(value), _BenchmarkTest10256_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10256', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10256_post(request: Request, values: list[str] = Form([], alias='BenchmarkTest10256')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest10256_collect(param))

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return RedirectResponse(bar, status_code=302)

		return RESPONSE
