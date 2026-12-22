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


async def _BenchmarkTest01444_fetch(value):
	await asyncio.sleep(0)
	return value


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01444', methods=['GET'])
	def BenchmarkTest01444_get():
		return BenchmarkTest01444_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01444', methods=['POST'])
	def BenchmarkTest01444_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01444")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01444_fetch(param))

		import yaml

		try:
			yobj = yaml.safe_load(bar)

			RESPONSE += (
				escape_for_html(yobj['text'])
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE

