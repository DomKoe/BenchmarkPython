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

from flask import redirect, url_for, request, make_response, render_template
from helpers.utils import escape_for_html

import asyncio


async def _BenchmarkTest01479_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01479_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01479_echo(value), _BenchmarkTest01479_echo('pearl'))
	return answers[1]


def init(app):

	@app.route('/benchmark/cmdi-00/BenchmarkTest01479', methods=['GET'])
	def BenchmarkTest01479_get():
		return BenchmarkTest01479_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01479', methods=['POST'])
	def BenchmarkTest01479_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01479")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01479_collect(param))

		import shlex
		import subprocess
		import helpers.utils

		try:
			word = shlex.quote(bar)

			proc = subprocess.run(['sh', '-c', f'echo "{word}"'], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

