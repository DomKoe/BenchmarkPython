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


async def _BenchmarkTest10194_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10194_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10194_echo(value), _BenchmarkTest10194_echo('pearl'))
	return answers[0]


def init(app):

	@app.get('/benchmark/xxe-00/BenchmarkTest10194', response_class=HTMLResponse)
	def BenchmarkTest10194_get(request: Request):
		response = FileResponse('templates/web/xxe-00/BenchmarkTest10194.html')
		response.set_cookie('BenchmarkTest10194', '%3Ct%3Ehello%3C%2Ft%3E',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/xxe-00/BenchmarkTest10194', response_class=HTMLResponse)
	def BenchmarkTest10194_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10194')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		bar = asyncio.run(_BenchmarkTest10194_collect(param))

		import xml.etree.ElementTree

		try:
			root = xml.etree.ElementTree.fromstring(bar)

			out = ''.join(root.itertext())

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except Exception:
			RESPONSE += (
				'There was an error reading your XML doc.'
			)

		return RESPONSE
