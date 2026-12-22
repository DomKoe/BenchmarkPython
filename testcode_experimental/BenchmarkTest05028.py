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


async def _BenchmarkTest05028_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05028_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05028_echo(value), _BenchmarkTest05028_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/ssti-00/BenchmarkTest05028', methods=['GET'])
	def BenchmarkTest05028_get():
		return BenchmarkTest05028_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05028', methods=['POST'])
	def BenchmarkTest05028_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05028")
		if not param:
		    param = ""

		bar = asyncio.run(_BenchmarkTest05028_collect(param))

		import flask

		try:
			RESPONSE += flask.render_template_string('<p>Hello ' + bar + '</p>')
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

