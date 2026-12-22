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

	@app.route('/benchmark/ldapi-00/BenchmarkTest01503', methods=['GET'])
	def BenchmarkTest01503_get():
		return BenchmarkTest01503_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01503', methods=['POST'])
	def BenchmarkTest01503_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01503', '')

		possible = "ABC"
		guess = possible[0]
		
		match guess:
			case 'A':
				bar = param
			case 'B':
				bar = 'bob'
			case 'C' | 'D':
				bar = param
			case _:
				bar = 'bob\'s your uncle'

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

