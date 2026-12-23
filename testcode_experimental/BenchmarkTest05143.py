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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05143', methods=['GET'])
	def BenchmarkTest05143_get():
		return BenchmarkTest05143_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05143', methods=['POST'])
	def BenchmarkTest05143_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05143")
		if not param:
			param = ""

		import base64
		tmp = base64.b64encode(param.encode('utf-8'))
		bar = base64.b64decode(tmp).decode('utf-8')

		import helpers.audit

		helpers.audit.logger.info('Search: ' + str(bar).replace('\r\n', ''))
		RESPONSE += 'Entry logged.'

		return RESPONSE

