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


async def _BenchmarkTest10052_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10052_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10052_echo(value), _BenchmarkTest10052_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/cmdi-00/BenchmarkTest10052', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10052_post(request: Request, param: str = Header('', alias='BenchmarkTest10052')):
		RESPONSE = ""

		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest10052_collect(param))

		import shlex
		import subprocess
		import helpers.utils

		try:
			word = shlex.quote(bar)

			proc = subprocess.run(['sh', '-c', f'echo {word}'], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE
