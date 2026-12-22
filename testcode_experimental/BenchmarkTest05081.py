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

	@app.route('/benchmark/nosqli-00/BenchmarkTest05081', methods=['GET'])
	def BenchmarkTest05081_get():
		return BenchmarkTest05081_post()

	@app.route('/benchmark/nosqli-00/BenchmarkTest05081', methods=['POST'])
	def BenchmarkTest05081_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest05081")
		param = ""
		if values:
			param = values[0]

		map5081 = {}
		map5081['keyA-5081'] = 'a-Value'
		map5081['keyB-5081'] = param
		map5081['keyC'] = 'another-Value'
		bar = map5081['keyB-5081']

		import helpers.db_mongo
		import helpers.utils

		if not isinstance(bar, str):
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			found = list(helpers.db_mongo.users().find({'username': bar}))
		except Exception:
			RESPONSE += 'Query failed.'
			return RESPONSE

		for user in found:
			RESPONSE += helpers.utils.escape_for_html(user['username']) + ' '

		return RESPONSE

