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


async def _BenchmarkTest05019_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05019_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05019_echo(value), _BenchmarkTest05019_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/ssrf-00/BenchmarkTest05019', methods=['GET'])
	def BenchmarkTest05019_get():
		response = make_response(render_template('web/ssrf-00/BenchmarkTest05019.html'))
		response.set_cookie('BenchmarkTest05019', 'http://127.0.0.1:5000/status',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05019_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05019', methods=['POST'])
	def BenchmarkTest05019_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05019", "noCookieValueSupplied"))

		bar = asyncio.run(_BenchmarkTest05019_collect(param))

		import helpers.outbound
		import helpers.utils

		pages = [helpers.outbound.SERVICE + '/status', helpers.outbound.SERVICE + '/health']
		if not isinstance(bar, str) or bar not in pages:
			RESPONSE += 'Rejected.'
			return RESPONSE

		url = pages[pages.index(bar)]

		try:
			with helpers.outbound.direct.open(url, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

