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


async def _BenchmarkTest10125_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10125_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10125_echo(value), _BenchmarkTest10125_echo('pearl'))
	return answers[1]


def init(app):

	@app.api_route('/benchmark/pathtraver-00/BenchmarkTest10125', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10125_post(request: Request):
		RESPONSE = ""

		param = request.query_params.get("BenchmarkTest10125", "")

		bar = asyncio.run(_BenchmarkTest10125_collect(param))

		import pathlib
		import helpers.utils

		try:
			testfiles = pathlib.Path(helpers.utils.TESTFILES_DIR)
			p = testfiles / bar
			RESPONSE += (
				f'The beginning of file: \'{escape_for_html(str(p))}\' is:\n\n'
				f'{escape_for_html(p.read_text()[:1000])}'
			)
		except OSError as e:
			RESPONSE += (
				f'Problem reading from file \'{escape_for_html(bar)}\': '
				f'{escape_for_html(e.strerror)}'
			)

		return RESPONSE
