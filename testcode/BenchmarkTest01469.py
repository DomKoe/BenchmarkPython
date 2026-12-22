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

def init(app):

	@app.route('/benchmark/sqli-00/BenchmarkTest01469', methods=['GET'])
	def BenchmarkTest01469_get():
		response = make_response(render_template('web/sqli-00/BenchmarkTest01469.html'))
		response.set_cookie('BenchmarkTest01469', '1',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01469_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01469', methods=['POST'])
	def BenchmarkTest01469_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01469", "noCookieValueSupplied"))

		num = 106
		
		bar = "This should never happen" if (7*42) - num > 200 else param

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

