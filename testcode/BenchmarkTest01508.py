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

	@app.route('/benchmark/ldapi-00/BenchmarkTest01508', methods=['GET'])
	def BenchmarkTest01508_get():
		return BenchmarkTest01508_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01508', methods=['POST'])
	def BenchmarkTest01508_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest01508")
		if not param:
			param = ""

		string91285 = 'help'
		string91285 += param
		string91285 += 'snapes on a plane'
		bar = string91285[4:-17]

		import helpers.ldap
		import ldap3
		from ldap3.utils.conv import escape_filter_chars

		base = 'ou=users,ou=system'
		try:
			text = escape_filter_chars(bar)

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

