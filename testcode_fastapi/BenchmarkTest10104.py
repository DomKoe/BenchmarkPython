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

def init(app):

	@app.get('/benchmark/xss-00/BenchmarkTest10104', response_class=HTMLResponse)
	def BenchmarkTest10104_get(request: Request):
		response = FileResponse('templates/web/xss-00/BenchmarkTest10104.html')
		response.set_cookie('BenchmarkTest10104', 'SafeText',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/xss-00/BenchmarkTest10104', response_class=HTMLResponse)
	def BenchmarkTest10104_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10104')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		possible = "ABC"
		guess = possible[1]
		
		match guess:
			case 'A':
				bar = param
			case 'B':
				bar = 'bob'
			case 'C' | 'D':
				bar = param
			case _:
				bar = 'bob\'s your uncle'

		otherarg = "static text"
		RESPONSE += (
			'bar is \'{0}\' and otherarg is \'{1}\''.format(bar, otherarg)
		)

		return RESPONSE
