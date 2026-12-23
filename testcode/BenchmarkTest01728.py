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

	@app.route('/benchmark/sqli-00/BenchmarkTest01728', methods=['GET'])
	def BenchmarkTest01728_get():
		return BenchmarkTest01728_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01728', methods=['POST'])
	def BenchmarkTest01728_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01728")
		if not param:
			param = ""

		import contextlib
		
		@contextlib.contextmanager
		def held(value):
			yield value
		
		with held(param) as kept:
			bar = kept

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

