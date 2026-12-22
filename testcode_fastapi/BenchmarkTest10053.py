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

	@app.get('/benchmark/cmdi-00/BenchmarkTest10053', response_class=HTMLResponse)
	def BenchmarkTest10053_get(request: Request):
		response = FileResponse('templates/web/cmdi-00/BenchmarkTest10053.html')
		response.set_cookie('BenchmarkTest10053', 'ECHOOO',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/cmdi-00/BenchmarkTest10053', response_class=HTMLResponse)
	def BenchmarkTest10053_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10053')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		import shlex
		import subprocess
		import helpers.utils

		try:
			word = shlex.quote(param)

			proc = subprocess.run(['sh', '-c', f'echo {word}'], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE
