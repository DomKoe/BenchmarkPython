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


async def _BenchmarkTest10075_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10075_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10075_echo(value), _BenchmarkTest10075_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/codeinj-00/BenchmarkTest10075', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10075_post(request: Request, param: str = Form('', alias='BenchmarkTest10075')):
		RESPONSE = ""

		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest10075_collect(param))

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
