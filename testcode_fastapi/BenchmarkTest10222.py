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

class _BenchmarkTest10222_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.api_route('/benchmark/deserialization-00/BenchmarkTest10222', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10222_post(request: Request, upload: UploadFile = File(None, alias='BenchmarkTest10222')):
		RESPONSE = ""

		param = ''
		if upload is not None:
			param = upload.file.read().decode('utf-8')

		holder = _BenchmarkTest10222_Holder(param)
		bar = holder.read()

		import yaml

		try:
			yobj = yaml.safe_load(bar)

			RESPONSE += (
				escape_for_html(yobj['text'])
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE
