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

	@app.route('/benchmark/sqli-00/BenchmarkTest01572', methods=['GET'])
	def BenchmarkTest01572_get():
		return BenchmarkTest01572_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01572', methods=['POST'])
	def BenchmarkTest01572_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01572")
		if not param:
			param = ""

		bar = ""
		if param:
			lst = []
			lst.append('safe')
			lst.append(param)
			lst.append('moresafe')
			lst.pop(0)
			bar = lst[0]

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

