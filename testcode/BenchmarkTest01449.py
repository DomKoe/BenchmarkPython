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


async def _BenchmarkTest01449_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01449_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01449_echo(value), _BenchmarkTest01449_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/redirect-00/BenchmarkTest01449', methods=['GET'])
	def BenchmarkTest01449_get():
		return BenchmarkTest01449_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01449', methods=['POST'])
	def BenchmarkTest01449_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01449")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01449_collect(param))

		import flask
		import urllib.parse

		try:
			url = urllib.parse.urlparse(bar)
			if url.netloc not in ['google.com'] or url.scheme != 'https':
				RESPONSE += (
					'Invalid URL.'
				)
				return RESPONSE
		except:
			RESPONSE += (
				'Error parsing URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

