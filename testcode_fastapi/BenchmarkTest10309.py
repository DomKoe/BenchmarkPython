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

	@app.api_route('/benchmark/weakrand-00/BenchmarkTest10309', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10309_post(request: Request, param: str = Body('', embed=True, alias='BenchmarkTest10309')):
		RESPONSE = ""

		if not param:
			param = ""

		def capture(value, other):
			def read():
				return value
			return read
		
		bar = capture(param, 'safe')()

		import random
		import string
		from helpers.utils import mysession

		num = 'BenchmarkTest10309'[13:]
		user = f'Ines{num}'
		cookie = f'rememberMe{num}'
		value = ''.join(random.choices(string.ascii_letters + string.digits, k=32))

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
