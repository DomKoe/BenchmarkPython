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

	@app.api_route('/benchmark/deserialization-00/BenchmarkTest10213', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10213_post(request: Request, values: list[str] = Form([], alias='BenchmarkTest10213')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		map10213 = {}
		map10213['keyA-10213'] = 'a-Value'
		map10213['keyB-10213'] = param
		map10213['keyC'] = 'another-Value'
		bar = map10213['keyB-10213']

		import yaml

		try:
			yobj = yaml.load(bar, Loader=yaml.Loader)

			RESPONSE += (
				escape_for_html(yobj['text'])
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE
