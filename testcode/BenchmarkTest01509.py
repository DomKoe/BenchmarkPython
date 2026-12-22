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

	@app.route('/benchmark/ldapi-00/BenchmarkTest01509', methods=['GET'])
	def BenchmarkTest01509_get():
		return BenchmarkTest01509_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01509', methods=['POST'])
	def BenchmarkTest01509_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01509', '')

		map69642 = {}
		map69642['keyA-69642'] = 'a-Value'
		map69642['keyB-69642'] = param
		map69642['keyC'] = 'another-Value'
		bar = map69642['keyB-69642']

		import helpers.ldap
		import ldap3
		import re

		if not isinstance(bar, str) or not re.fullmatch(r'[A-Za-z0-9 ]+', bar):
			RESPONSE += (
				'Invalid name.'
			)
			return RESPONSE

		base = 'ou=users,ou=system'
		try:
			text = bar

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

