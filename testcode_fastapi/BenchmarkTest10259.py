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

	@app.api_route('/benchmark/redirect-00/BenchmarkTest10259', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10259_post(request: Request, upload: UploadFile = File(None, alias='BenchmarkTest10259')):
		RESPONSE = ""

		param = ''
		if upload is not None:
			param = upload.file.read().decode('utf-8')

		import urllib.parse

		try:
			url = urllib.parse.urlparse(param)
			if url.netloc not in ['google.com'] or url.scheme != 'https':
				RESPONSE += (
					'Invalid URL.'
				)
				return RESPONSE
		except:
			RESPONSE += (
				'Error parsing URL.'
			)
			return RESPONSE

		return RedirectResponse(param, status_code=302)

		return RESPONSE
