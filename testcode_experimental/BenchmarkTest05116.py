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


async def _BenchmarkTest05116_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05116_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05116_echo(value), _BenchmarkTest05116_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/nosqli-00/BenchmarkTest05116', methods=['GET'])
	def BenchmarkTest05116_get():
		return BenchmarkTest05116_post()

	@app.route('/benchmark/nosqli-00/BenchmarkTest05116', methods=['POST'])
	def BenchmarkTest05116_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05116")
		if not param:
		    param = ""

		bar = asyncio.run(_BenchmarkTest05116_collect(param))

		import helpers.db_mongo
		import helpers.utils

		try:
			found = list(helpers.db_mongo.users().find({'username': {'$in': [str(bar)]}}))
		except Exception:
			RESPONSE += 'Query failed.'
			return RESPONSE

		for user in found:
			RESPONSE += helpers.utils.escape_for_html(user['username']) + ' '

		return RESPONSE

