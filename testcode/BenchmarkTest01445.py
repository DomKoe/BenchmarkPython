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

import asyncio


async def _BenchmarkTest01445_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01445_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01445_echo(value), _BenchmarkTest01445_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/ldapi-00/BenchmarkTest01445', methods=['GET'])
	def BenchmarkTest01445_get():
		return BenchmarkTest01445_post()

	@app.route('/benchmark/ldapi-00/BenchmarkTest01445', methods=['POST'])
	def BenchmarkTest01445_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01445")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01445_collect(param))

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
					f'Record found with name {e['uid']}<br>'
					f'Address: {e['street']}<br>'
				)
				found = True
			conn.unbind()

			if not found:
				RESPONSE += (
					f'LDAP query results: nothing found for query: {helpers.utils.escape_for_html(filter)}'
				)
		except:
			RESPONSE += (
				"Error processing LDAP query."
			)

		return RESPONSE

