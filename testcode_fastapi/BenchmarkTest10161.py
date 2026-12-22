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

import asyncio


async def _BenchmarkTest10161_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest10161_collect(value):
	answers = await asyncio.gather(_BenchmarkTest10161_echo(value), _BenchmarkTest10161_echo('pearl'))
	return answers[0]


def init(app):

	@app.api_route('/benchmark/ldapi-00/BenchmarkTest10161', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10161_post(request: Request, upload: UploadFile = File(None, alias='BenchmarkTest10161')):
		RESPONSE = ""

		param = ''
		if upload is not None:
			param = upload.file.read().decode('utf-8')

		bar = asyncio.run(_BenchmarkTest10161_collect(param))

		import helpers.ldap
		import ldap3

		base = 'ou=users,ou=system'
		filter = f'(&(objectclass=person)(uid={bar}))'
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
		except IOError:
			RESPONSE += (
				"Error processing LDAP query."
			)

		return RESPONSE
