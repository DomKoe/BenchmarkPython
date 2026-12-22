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


async def _BenchmarkTest05030_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05030_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05030_echo(value), _BenchmarkTest05030_echo('pearl'))
	return answers[1]


def init(app):

	@app.route('/benchmark/ssti-00/BenchmarkTest05030', methods=['GET'])
	def BenchmarkTest05030_get():
		return BenchmarkTest05030_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05030', methods=['POST'])
	def BenchmarkTest05030_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05030")
		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest05030_collect(param))

		import flask

		try:
			RESPONSE += flask.render_template_string('<p>Hello ' + bar + '</p>')
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

