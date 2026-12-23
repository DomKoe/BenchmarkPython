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


async def _BenchmarkTest05199_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05199_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05199_echo(value), _BenchmarkTest05199_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/csvi-00/BenchmarkTest05199', methods=['GET'])
	def BenchmarkTest05199_get():
		return BenchmarkTest05199_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05199', methods=['POST'])
	def BenchmarkTest05199_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05199")
		if not param:
		    param = ""

		bar = asyncio.run(_BenchmarkTest05199_collect(param))

		import csv
		import io
		import flask

		entry = str(bar)
		if not entry.isalnum():
			return 'Rejected.'
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

