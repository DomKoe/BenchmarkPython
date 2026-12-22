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


async def _BenchmarkTest10264_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10264_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10264_echo(value), _BenchmarkTest10264_echo('pearl'))
	return answers[1]


def init(app):

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10264', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10264_post(request: Request, param: str = Form('', alias='BenchmarkTest10264')):
		RESPONSE = ""

		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest10264_collect(param))

		import urllib.parse

		try:
			url = urllib.parse.urlparse(bar)
			if url.netloc not in ['google.com'] or url.scheme != 'https':
				RESPONSE += (
					'Invalid URL.'
				)
				return RESPONSE
		except:
			RESPONSE += (
				'Error parsing URL.'
			)
			return RESPONSE

		return RedirectResponse(bar, status_code=302)

		return RESPONSE
