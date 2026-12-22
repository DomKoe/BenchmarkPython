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

	@app.api_route('/benchmark/codeinj-00/BenchmarkTest10059', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10059_post(request: Request, param: str = Body('', embed=True, alias='BenchmarkTest10059')):
		RESPONSE = ""

		if not param:
			param = ""

		map10059 = {}
		map10059['keyA-10059'] = 'a-Value'
		map10059['keyB-10059'] = param
		map10059['keyC'] = 'another-Value'
		bar = map10059['keyB-10059']

		try:
			RESPONSE += (
				eval(bar)
			)
		except:
			RESPONSE += (
				f'Error evaluating expression \'{escape_for_html(bar)}\''
			)

		return RESPONSE
