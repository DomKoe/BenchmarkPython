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

	@app.get('/benchmark/deserialization-00/BenchmarkTest10217', response_class=HTMLResponse)
	def BenchmarkTest10217_get(request: Request):
		response = FileResponse('templates/web/deserialization-00/BenchmarkTest10217.html')
		response.set_cookie('BenchmarkTest10217', 'name%3A+safe+data%0Atext%3A+act+like+this+is+conf+data',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/deserialization-00/BenchmarkTest10217', response_class=HTMLResponse)
	def BenchmarkTest10217_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10217')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		import configparser
		
		bar = 'safe!'
		conf10217 = configparser.ConfigParser()
		conf10217.add_section('section10217')
		conf10217.set('section10217', 'keyA-10217', 'a_Value')
		conf10217.set('section10217', 'keyB-10217', param)
		bar = conf10217.get('section10217', 'keyA-10217')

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
