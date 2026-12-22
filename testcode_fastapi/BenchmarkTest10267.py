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

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10267/{item:path}', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10267_post(request: Request, param: str = Path(alias='item')):
		RESPONSE = ""

		if not param:
			param = ""

		string10267 = 'help'
		string10267 += param
		string10267 += 'snapes on a plane'
		bar = string10267[4:-17]

		targets = {'home': '/benchmark/', 'search': 'https://google.com/'}
		return RedirectResponse(targets.get(str(bar), '/benchmark/'), status_code=302)

		return RESPONSE
