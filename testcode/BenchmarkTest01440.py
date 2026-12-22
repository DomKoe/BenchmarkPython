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


async def _BenchmarkTest01440_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01440_second(value):
	results = await asyncio.gather(_BenchmarkTest01440_echo(value), _BenchmarkTest01440_echo('second_result'))
	return results[1]


def init(app):

	@app.route('/benchmark/codeinj-00/BenchmarkTest01440', methods=['GET'])
	def BenchmarkTest01440_get():
		return BenchmarkTest01440_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01440', methods=['POST'])
	def BenchmarkTest01440_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01440")
		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest01440_second(param))

		try:
			exec(bar)
		except:
			RESPONSE += (
				f'Error executing statement \'{escape_for_html(bar)}\''
			)

		return RESPONSE

