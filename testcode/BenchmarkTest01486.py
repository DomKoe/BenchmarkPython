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


async def _BenchmarkTest01486_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01486_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01486_echo(value), _BenchmarkTest01486_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/cmdi-00/BenchmarkTest01486', methods=['GET'])
	def BenchmarkTest01486_get():
		return BenchmarkTest01486_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01486', methods=['POST'])
	def BenchmarkTest01486_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01486")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01486_collect(param))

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

