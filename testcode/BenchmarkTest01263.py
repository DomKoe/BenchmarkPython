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

def _BenchmarkTest01263_unwrap(v):
	return v if v else ''


def init(app):

	@app.route('/benchmark/ldapi-00/BenchmarkTest01263', methods=['GET'])
	def BenchmarkTest01263_get():
		import flask
		flask.session['BenchmarkTest01263_value'] = request.headers.get('BenchmarkTest01263', '')
		return BenchmarkTest01263_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01263', methods=['POST'])
	def BenchmarkTest01263_post():
		RESPONSE = ""

		import flask
		bar = _BenchmarkTest01263_unwrap(flask.session.get('BenchmarkTest01263_value'))

		import helpers.ldap
		import ldap3

		base = 'ou=users,ou=system'
		filter = f'(&(objectclass=person)(|(uid={bar})(street=The streetz 4 Ms bar)))'
		try:
			conn = helpers.ldap.get_connection()
			conn.search(base, filter, attributes=ldap3.ALL_ATTRIBUTES)
			found = False
			for e in conn.entries:
				RESPONSE += (
					f'LDAP query results:<br>'
					f'Record found with name {e["uid"]}<br>'
					f'Address: {e["street"]}<br>'
				)
				found = True
			conn.unbind()

			if not found:
				RESPONSE += (
					f'LDAP query results: nothing found for query: {escape_for_html(filter)}'
				)
		except:
			RESPONSE += (
				"Error processing LDAP query."
			)

		return RESPONSE

