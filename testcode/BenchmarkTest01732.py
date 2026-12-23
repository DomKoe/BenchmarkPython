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

	@app.route('/benchmark/sqli-00/BenchmarkTest01732', methods=['GET'])
	def BenchmarkTest01732_get():
		return BenchmarkTest01732_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01732', methods=['POST'])
	def BenchmarkTest01732_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01732")
		if not param:
			param = ""

		tmp = param.encode('utf-8').hex()
		bar = bytes.fromhex(tmp).decode('utf-8')

		import sqlite3
		import helpers.db_sqlite

		text = str(bar).replace('\'', '\\\'')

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

