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


async def _BenchmarkTest01438_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01438_second(value):
	results = await asyncio.gather(_BenchmarkTest01438_echo(value), _BenchmarkTest01438_echo('second_result'))
	return results[1]


def init(app):

	@app.route('/benchmark/cmdi-00/BenchmarkTest01438', methods=['GET'])
	def BenchmarkTest01438_get():
		return BenchmarkTest01438_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01438', methods=['POST'])
	def BenchmarkTest01438_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01438")
		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest01438_second(param))

		import platform
		import subprocess
		import helpers.utils

		argStr = ""
		if platform.system() == "Windows":
			argStr = "cmd.exe /c "
		else:
			argStr = "sh -c "
		argStr += f"echo {bar}"

		try:
			proc = subprocess.run(argStr, shell=True, capture_output=True, encoding="utf-8")

			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except IOError:
			RESPONSE += (
				"Problem executing cmdi - subprocess.run(list) Test Case"
			)

		return RESPONSE

