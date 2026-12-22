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

	@app.get('/benchmark/codeinj-00/BenchmarkTest10065', response_class=HTMLResponse)
	def BenchmarkTest10065_get(request: Request):
		response = FileResponse('templates/web/codeinj-00/BenchmarkTest10065.html')
		response.set_cookie('BenchmarkTest10065', '%27RESPONSE+%2B%3D+%5C%27ECHOOO%5C%27%27',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/codeinj-00/BenchmarkTest10065', response_class=HTMLResponse)
	def BenchmarkTest10065_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10065')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		try:
			exec(param)
		except:
			RESPONSE += (
				f'Error executing statement \'{escape_for_html(param)}\''
			)

		return RESPONSE
