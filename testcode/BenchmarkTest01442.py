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


async def _BenchmarkTest01442_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01442_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01442_echo(value), _BenchmarkTest01442_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01442', methods=['GET'])
	def BenchmarkTest01442_get():
		return BenchmarkTest01442_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01442', methods=['POST'])
	def BenchmarkTest01442_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01442")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01442_collect(param))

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

