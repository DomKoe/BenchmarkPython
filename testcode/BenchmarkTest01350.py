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

	@app.route('/benchmark/sqli-00/BenchmarkTest01350', methods=['GET'])
	def BenchmarkTest01350_get():
		import flask
		flask.session['BenchmarkTest01350_value'] = request.headers.get('BenchmarkTest01350', '')
		return BenchmarkTest01350_post()

	@app.route('/benchmark/sqli-00/BenchmarkTest01350', methods=['POST'])
	def BenchmarkTest01350_post():
		RESPONSE = ""

		import flask
		param = flask.session.get('BenchmarkTest01350_value', '')

		import configparser
		
		bar = 'safe!'
		conf1350 = configparser.ConfigParser()
		conf1350.add_section('section1350')
		conf1350.set('section1350', 'keyA-1350', 'a_Value')
		conf1350.set('section1350', 'keyB-1350', param)
		bar = conf1350.get('section1350', 'keyA-1350')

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

