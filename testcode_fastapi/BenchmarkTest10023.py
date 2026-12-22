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

def _BenchmarkTest10023_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.api_route('/benchmark/sqli-00/BenchmarkTest10023', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10023_post(request: Request, values: list[str] = Form([], alias='BenchmarkTest10023')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		bar = _BenchmarkTest10023_prepare(param)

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
