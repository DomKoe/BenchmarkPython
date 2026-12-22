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

	@app.api_route('/benchmark/securecookie-00/BenchmarkTest10275', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10275_post(request: Request, param: str = Query('', alias='BenchmarkTest10275')):
		RESPONSE = ""

		if not param:
			param = ""

		map10275 = {}
		map10275['keyA-10275'] = 'a-Value'
		map10275['keyB-10275'] = param
		map10275['keyC'] = 'another-Value'
		bar = map10275['keyB-10275']

		import io
		import helpers.utils

		input = ''
		if isinstance(bar, str):
			input = bar.encode('utf-8')
		elif isinstance(bar, io.IOBase):
			input = bar.read(1000)

		cookie = 'SomeCookie'
		value = input.decode('utf-8')

		RESPONSE += (
			f'Created cookie: \'{cookie}\' with value \'{helpers.utils.escape_for_html(value)}\' and secure flag set to false.'
		)

		RESPONSE = HTMLResponse(RESPONSE)
		RESPONSE.set_cookie(cookie, value,
			path=request.url.path,
			secure=True,
			httponly=True)

		return RESPONSE
