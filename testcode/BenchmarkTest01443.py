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


async def _BenchmarkTest01443_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01443_second(value):
	results = await asyncio.gather(_BenchmarkTest01443_echo(value), _BenchmarkTest01443_echo('second_result'))
	return results[1]


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01443', methods=['GET'])
	def BenchmarkTest01443_get():
		return BenchmarkTest01443_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01443', methods=['POST'])
	def BenchmarkTest01443_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01443")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01443_second(param))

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

