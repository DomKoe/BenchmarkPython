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

	@app.route('/benchmark/sqli-00/BenchmarkTest01574', methods=['GET'])
	def BenchmarkTest01574_get():
		response = make_response(render_template('web/sqli-00/BenchmarkTest01574.html'))
		response.set_cookie('BenchmarkTest01574', 'bar',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01574_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01574', methods=['POST'])
	def BenchmarkTest01574_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01574", "noCookieValueSupplied"))

		TestParam = "This should never happen"
		if 'should' not in TestParam:
			bar = "Ifnot case passed"
		else:
			bar = param

		import sqlite3
		import helpers.db_sqlite

		try:
			values = str(bar).split(',')
			marks = ', '.join('?' * len(values))
			sql = f'SELECT username from USERS where password IN ({marks})'
			con = helpers.db_sqlite.get_connection()
			cur = con.cursor()
			cur.execute(sql, values)
			RESPONSE += (
				helpers.db_sqlite.results(cur, sql)
			)
			con.close()
		except (sqlite3.Error, ValueError):
			RESPONSE += (
				'Error processing the query.'
			)

		return RESPONSE

