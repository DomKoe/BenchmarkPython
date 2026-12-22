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

def init(app):

	@app.get('/benchmark/sqli-00/BenchmarkTest10016', response_class=HTMLResponse)
	def BenchmarkTest10016_get(request: Request):
		response = FileResponse('templates/web/sqli-00/BenchmarkTest10016.html')
		response.set_cookie('BenchmarkTest10016', 'bar',
			max_age=60*3,
			secure=True,
			path=request.url.path,
			domain='localhost')
		return response

	@app.post('/benchmark/sqli-00/BenchmarkTest10016', response_class=HTMLResponse)
	def BenchmarkTest10016_post(request: Request, cookie: str = Cookie('noCookieValueSupplied', alias='BenchmarkTest10016')):
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(cookie)

		map10016 = {}
		map10016['keyA-10016'] = 'a-Value'
		map10016['keyB-10016'] = param
		map10016['keyC'] = 'another-Value'
		bar = map10016['keyB-10016']

		import sqlite3
		import helpers.db_sqlite

		text = str(bar).replace('\'', '\'\'')

		try:
			sql = f'SELECT username from USERS where password = \'{text}\''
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
