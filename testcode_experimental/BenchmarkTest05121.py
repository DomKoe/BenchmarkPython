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

	@app.route('/benchmark/nosqli-00/BenchmarkTest05121', methods=['GET'])
	def BenchmarkTest05121_get():
		return BenchmarkTest05121_post()

	@app.route('/benchmark/nosqli-00/BenchmarkTest05121', methods=['POST'])
	def BenchmarkTest05121_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05121")
		param = ""
		if values:
			param = values[0]

		map50820 = {}
		map50820['keyA-50820'] = 'a-Value'
		map50820['keyB-50820'] = param
		map50820['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map50820['keyB-50820']
		bar = map50820['keyA-50820']

		import helpers.db_mongo
		import helpers.utils

		try:
			found = list(helpers.db_mongo.users().find({'username': {'$regex': '^' + str(bar)}}))
		except Exception:
			RESPONSE += 'Query failed.'
			return RESPONSE

		for user in found:
			RESPONSE += helpers.utils.escape_for_html(user['username']) + ' '

		return RESPONSE

