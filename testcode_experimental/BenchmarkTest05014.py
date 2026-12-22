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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05014', methods=['GET'])
	def BenchmarkTest05014_get():
		return BenchmarkTest05014_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05014', methods=['POST'])
	def BenchmarkTest05014_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05014")
		param = ""
		if values:
			param = values[0]

		bar = param

		import urllib.request
		import helpers.utils

		address = str(bar).lower()
		if '127.0.0.1' in address or 'localhost' in address:
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			with urllib.request.urlopen(address, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

