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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05149', methods=['GET'])
	def BenchmarkTest05149_get():
		return BenchmarkTest05149_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05149', methods=['POST'])
	def BenchmarkTest05149_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05149")
		if not param:
			param = ""

		superstring = f'42552{param}abcd'
		bar = superstring[len('42552'):len(superstring)-5]

		import helpers.audit

		helpers.audit.logger.info('Search: %r', bar)
		RESPONSE += 'Entry logged.'

		return RESPONSE

