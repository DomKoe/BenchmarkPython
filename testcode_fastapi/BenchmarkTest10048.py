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

	@app.api_route('/benchmark/cmdi-00/BenchmarkTest10048', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10048_post(request: Request):
		RESPONSE = ""

		param = request.query_params.get("BenchmarkTest10048", "")

		map10048 = {}
		map10048['keyA-10048'] = 'a-Value'
		map10048['keyB-10048'] = param
		map10048['keyC'] = 'another-Value'
		bar = map10048['keyB-10048']

		import subprocess
		import helpers.utils

		try:
			words = ['sh', '-c', 'echo "$1"', 'sh', bar]

			proc = subprocess.run(words, capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE
