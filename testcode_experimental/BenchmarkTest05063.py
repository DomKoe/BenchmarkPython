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

class _BenchmarkTest05063_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/nosqli-00/BenchmarkTest05063', methods=['GET'])
	def BenchmarkTest05063_get():
		return BenchmarkTest05063_post()

	@app.route('/benchmark/nosqli-00/BenchmarkTest05063', methods=['POST'])
	def BenchmarkTest05063_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05063', '')

		holder = _BenchmarkTest05063_Holder(param)
		bar = holder.read()

		import helpers.db_mongo
		import helpers.utils

		if isinstance(bar, str) and '$' in bar:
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

