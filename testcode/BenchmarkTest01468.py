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


async def _BenchmarkTest01468_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01468_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01468_echo(value), _BenchmarkTest01468_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/sqli-00/BenchmarkTest01468', methods=['GET'])
	def BenchmarkTest01468_get():
		return BenchmarkTest01468_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01468', methods=['POST'])
	def BenchmarkTest01468_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01468")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01468_collect(param))

		import sqlite3
		import helpers.db_sqlite

		try:
			number = int(bar)
		except (TypeError, ValueError, OverflowError):
			RESPONSE += (
				'Invalid number.'
			)
			return RESPONSE

		try:
			sql = f'SELECT username from USERS where userid = {number}'
			con = helpers.db_sqlite.get_connection()
			cur = con.cursor()
			cur.execute(sql)
			RESPONSE += (
				helpers.db_sqlite.results(cur, sql)
			)
			con.close()
		except (sqlite3.Error, ValueError):
			RESPONSE += (
				'Error processing the query.'
			)

		return RESPONSE

