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

def _BenchmarkTest10079_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.api_route('/benchmark/xss-00/BenchmarkTest10079', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	async def BenchmarkTest10079_post(request: Request):
		RESPONSE = ""

		data = await request.json()
		param = data.get('BenchmarkTest10079', '') if hasattr(data, 'get') else ''

		bar = _BenchmarkTest10079_prepare(param)

		RESPONSE += (
			f'Parameter value: {bar}'
		)

		return RESPONSE
