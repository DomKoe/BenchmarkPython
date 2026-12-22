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

from typing import Any

from fastapi import Body, Cookie, File, Form, Header, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from helpers.utils import escape_for_html

def init(app):

	@app.api_route('/benchmark/ldapi-00/BenchmarkTest10178', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10178_post(request: Request, values: list[str] = Form([], alias='BenchmarkTest10178')):
		RESPONSE = ""

		param = ""
		if values:
			param = values[0]

		string10178 = ''
		data12 = ''
		copy = string10178
		string10178 = ''
		string10178 += param
		copy += 'SomeOKString'
		bar = copy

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
