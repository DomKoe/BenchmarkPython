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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05139', methods=['GET'])
	def BenchmarkTest05139_get():
		return BenchmarkTest05139_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05139', methods=['POST'])
	def BenchmarkTest05139_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05139")
		param = ""
		if values:
			param = values[0]

		map77747 = {}
		map77747['keyA-77747'] = 'a-Value'
		map77747['keyB-77747'] = param
		map77747['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map77747['keyB-77747']
		bar = map77747['keyA-77747']

		import helpers.audit

		helpers.audit.logger.info('Search: ' + str(bar).replace('\n', ''))
		RESPONSE += 'Entry logged.'

		return RESPONSE

