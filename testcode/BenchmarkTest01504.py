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

	@app.route('/benchmark/ldapi-00/BenchmarkTest01504', methods=['GET'])
	def BenchmarkTest01504_get():
		response = make_response(render_template('web/ldapi-00/BenchmarkTest01504.html'))
		response.set_cookie('BenchmarkTest01504', 'Ms+Bar',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01504_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01504', methods=['POST'])
	def BenchmarkTest01504_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01504", "noCookieValueSupplied"))

		string38972 = ''
		data12 = ''
		copy = string38972
		string38972 = ''
		string38972 += param
		copy += 'SomeOKString'
		bar = copy

		import helpers.ldap
		import ldap3
		from ldap3.utils.dn import escape_rdn

		base = 'ou=users,ou=system'
		try:
			text = escape_rdn(bar)

			query = f'(&(objectclass=person)(uid={text}))'
			conn = helpers.ldap.get_connection()
			conn.search(base, query, attributes=ldap3.ALL_ATTRIBUTES)
			for e in conn.entries:
				RESPONSE += (
					f'LDAP query results:<br>'
					f'Record found with name {e["uid"]}<br>'
					f'Address: {e["street"]}<br>'
				)
			if not conn.entries:
				RESPONSE += (
					f'LDAP query results: nothing found for query: {escape_for_html(query)}'
				)
			conn.unbind()
		except Exception:
			RESPONSE += (
				'Error processing LDAP query.'
			)

		return RESPONSE

