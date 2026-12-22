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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05010', methods=['GET'])
	def BenchmarkTest05010_get():
		return BenchmarkTest05010_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05010', methods=['POST'])
	def BenchmarkTest05010_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05010")
		if not param:
			param = ""

		import base64
		tmp = base64.b64encode(param.encode('utf-8'))
		bar = base64.b64decode(tmp).decode('utf-8')

		import urllib.request
		import helpers.outbound
		import helpers.utils

		if helpers.outbound.NETLOC not in str(bar):
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			with urllib.request.urlopen(str(bar), timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

