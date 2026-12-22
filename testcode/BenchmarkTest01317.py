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

	@app.route('/benchmark/sqli-00/BenchmarkTest01317', methods=['GET'])
	def BenchmarkTest01317_get():
		return BenchmarkTest01317_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01317', methods=['POST'])
	def BenchmarkTest01317_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01317' in request.files:
			param = request.files['BenchmarkTest01317'].read().decode('utf-8')

		import configparser
		
		bar = 'safe!'
		conf1317 = configparser.ConfigParser()
		conf1317.add_section('section1317')
		conf1317.set('section1317', 'keyA-1317', 'a-Value')
		conf1317.set('section1317', 'keyB-1317', param)
		bar = conf1317.get('section1317', 'keyB-1317')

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

