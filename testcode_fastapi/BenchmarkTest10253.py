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

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10253', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10253_post(request: Request, param: str = Header('', alias='BenchmarkTest10253')):
		RESPONSE = ""

		if not param:
			param = ""

		map10253 = {}
		map10253['keyA-10253'] = 'a-Value'
		map10253['keyB-10253'] = param
		map10253['keyC'] = 'another-Value'
		bar = map10253['keyB-10253']

		if not isinstance(bar, str) or not bar.startswith('/'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return RedirectResponse(bar, status_code=302)

		return RESPONSE
