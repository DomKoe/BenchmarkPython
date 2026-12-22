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

import asyncio


async def _BenchmarkTest10205_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10205_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10205_echo(value), _BenchmarkTest10205_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/deserialization-00/BenchmarkTest10205', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10205_post(request: Request, param: str = Header('', alias='BenchmarkTest10205')):
		RESPONSE = ""

		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest10205_collect(param))

		import pickle
		import base64
		import helpers.utils

		helpers.utils.sharedstr = "no pickles to be seen here"

		try:
			unpickled = pickle.loads(base64.urlsafe_b64decode(bar))
		except:
			RESPONSE += (
				'Unpickling failed!'
			)
			return RESPONSE

		RESPONSE += (
			f'shared string is {helpers.utils.sharedstr}'
		)

		return RESPONSE
