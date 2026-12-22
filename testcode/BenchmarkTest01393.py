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

class _BenchmarkTest01393_Holder:
	def __init__(self, value):
		self.value = value
		self.fallback = 'stored_default'

	def read(self):
		return self.fallback


def init(app):

	@app.route('/benchmark/sqli-00/BenchmarkTest01393', methods=['GET'])
	def BenchmarkTest01393_get():
		return BenchmarkTest01393_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01393', methods=['POST'])
	def BenchmarkTest01393_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01393")
		if not param:
			param = ""

		holder = _BenchmarkTest01393_Holder(param)
		bar = holder.read()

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

