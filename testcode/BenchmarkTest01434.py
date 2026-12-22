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


async def _BenchmarkTest01434_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01434_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01434_echo(value), _BenchmarkTest01434_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/sqli-00/BenchmarkTest01434', methods=['GET'])
	def BenchmarkTest01434_get():
		return BenchmarkTest01434_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01434', methods=['POST'])
	def BenchmarkTest01434_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01434")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01434_collect(param))

		import helpers.db_sqlite

		sql = f'SELECT username from USERS where password = \'{bar}\''
		con = helpers.db_sqlite.get_connection()
		cur = con.cursor()
		cur.execute(sql)
		RESPONSE += (
			helpers.db_sqlite.results(cur, sql)
		)
		con.close()

		return RESPONSE

