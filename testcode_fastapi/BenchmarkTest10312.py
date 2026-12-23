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

def _BenchmarkTest10312_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.get('/benchmark/weakrand-00/BenchmarkTest10312', response_class=HTMLResponse)
	def BenchmarkTest10312_get(request: Request):
		response = FileResponse('templates/web/weakrand-00/BenchmarkTest10312.html')
		response.set_cookie('BenchmarkTest10312', 'whatever',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/weakrand-00/BenchmarkTest10312', response_class=HTMLResponse)
	def BenchmarkTest10312_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10312')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		bar = _BenchmarkTest10312_prepare(param)

		import random
		from helpers.utils import mysession

		num = 'BenchmarkTest10312'[13:]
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
