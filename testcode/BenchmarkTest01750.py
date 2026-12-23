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

def _BenchmarkTest01750_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/sqli-00/BenchmarkTest01750', methods=['GET'])
	def BenchmarkTest01750_get():
		return BenchmarkTest01750_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01750', methods=['POST'])
	def BenchmarkTest01750_post():
		RESPONSE = ""

		import urllib.parse

		fields = urllib.parse.parse_qs(request.get_data(as_text=True))
		param = fields.get("BenchmarkTest01750", [""])[0]

		bar = _BenchmarkTest01750_prepare(param)

		import helpers.db_sqlite

		sql = f'SELECT username from USERS where password = ?'
		con = helpers.db_sqlite.get_connection()
		cur = con.cursor()
		cur.execute(sql, (bar,))
		RESPONSE += (
			helpers.db_sqlite.results(cur, sql)
		)
		con.close()

		return RESPONSE

