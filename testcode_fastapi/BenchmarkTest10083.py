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

	@app.api_route('/benchmark/xss-00/BenchmarkTest10083', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10083_post(request: Request, param: str = Body('', embed=True, alias='BenchmarkTest10083')):
		RESPONSE = ""

		if not param:
			param = ""

		string10083 = ''
		data12 = ''
		copy = string10083
		string10083 = ''
		string10083 += param
		copy += 'SomeOKString'
		bar = copy

		RESPONSE += (
			f'Parameter value: {bar}'
		)

		return RESPONSE
