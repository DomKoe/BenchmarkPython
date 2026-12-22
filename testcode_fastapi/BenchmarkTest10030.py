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

from typing import Any

from fastapi import Body, Cookie, File, Form, Header, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from helpers.utils import escape_for_html

import asyncio


async def _BenchmarkTest10030_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10030_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10030_echo(value), _BenchmarkTest10030_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/sqli-00/BenchmarkTest10030', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10030_post(request: Request, values: list[str] = Query([], alias='BenchmarkTest10030')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest10030_collect(param))

		import sqlite3
		import helpers.db_sqlite

		columns = {'name': 'username', 'id': 'userid'}
		column = columns.get(str(bar), 'username')

		try:
			sql = f'SELECT username from USERS where {column} = \'User01\''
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
