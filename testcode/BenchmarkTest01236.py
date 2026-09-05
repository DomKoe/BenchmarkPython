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

	@app.route('/benchmark/sqli-00/BenchmarkTest01236', methods=['GET'])
	def BenchmarkTest01236_get():
		return BenchmarkTest01236_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01236', methods=['POST'])
	def BenchmarkTest01236_post():
		RESPONSE = ""

		if 'BenchmarkTest01236' in request.files:
			request.files['BenchmarkTest01236'].read()  # read and discard
		bar = '12345'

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

