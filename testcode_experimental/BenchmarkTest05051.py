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


async def _BenchmarkTest05051_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05051_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05051_echo(value), _BenchmarkTest05051_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/ssti-00/BenchmarkTest05051', methods=['GET'])
	def BenchmarkTest05051_get():
		response = make_response(render_template('web/ssti-00/BenchmarkTest05051.html'))
		response.set_cookie('BenchmarkTest05051', 'SafeText',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05051_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05051', methods=['POST'])
	def BenchmarkTest05051_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05051", "noCookieValueSupplied"))

		bar = asyncio.run(_BenchmarkTest05051_collect(param))

		import flask
		import markupsafe

		if not isinstance(bar, str) or '{' in bar:
			RESPONSE += 'Rejected.'
			return RESPONSE

		text = str(markupsafe.escape(bar))
		RESPONSE += flask.render_template_string('<p>Hello ' + text + '</p>')

		return RESPONSE

