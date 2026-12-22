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

def _BenchmarkTest05062_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/nosqli-00/BenchmarkTest05062', methods=['GET'])
	def BenchmarkTest05062_get():
		return BenchmarkTest05062_post()

	@app.route('/benchmark/nosqli-00/BenchmarkTest05062', methods=['POST'])
	def BenchmarkTest05062_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05062', '')

		bar = _BenchmarkTest05062_prepare(param)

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

