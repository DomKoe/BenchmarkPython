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

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10270', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	async def BenchmarkTest10270_post(request: Request):
		RESPONSE = ""

		data = await request.json()
		param = data.get('BenchmarkTest10270', '') if hasattr(data, 'get') else ''

		string10270 = ''
		data12 = ''
		copy = string10270
		string10270 = ''
		string10270 += param
		copy += 'SomeOKString'
		bar = copy

		targets = {'home': '/benchmark/', 'search': 'https://google.com/'}
		return RedirectResponse(targets.get(str(bar), '/benchmark/'), status_code=302)

		return RESPONSE
