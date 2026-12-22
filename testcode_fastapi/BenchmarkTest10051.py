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

	@app.api_route('/benchmark/cmdi-00/BenchmarkTest10051', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10051_post(request: Request, param: str = Form('', alias='BenchmarkTest10051')):
		RESPONSE = ""

		if not param:
			param = ""

		import configparser
		
		bar = 'safe!'
		conf10051 = configparser.ConfigParser()
		conf10051.add_section('section10051')
		conf10051.set('section10051', 'keyA-10051', 'a_Value')
		conf10051.set('section10051', 'keyB-10051', param)
		bar = conf10051.get('section10051', 'keyA-10051')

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
