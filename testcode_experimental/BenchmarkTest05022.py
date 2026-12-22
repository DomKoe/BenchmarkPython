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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05022', methods=['GET'])
	def BenchmarkTest05022_get():
		return BenchmarkTest05022_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05022', methods=['POST'])
	def BenchmarkTest05022_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05022")
		param = ""
		if values:
			param = values[0]

		string5022 = 'help'
		string5022 += param
		string5022 += 'snapes on a plane'
		bar = string5022[4:-17]

		import urllib.parse
		import helpers.outbound
		import helpers.utils

		try:
			parts = urllib.parse.urlsplit(bar if isinstance(bar, str) else '')
		except ValueError:
			parts = urllib.parse.urlsplit('')
		if (parts.scheme != 'http' or parts.netloc != helpers.outbound.NETLOC
				or parts.path not in ('/status', '/health')):
			RESPONSE += 'Rejected.'
			return RESPONSE

		url = helpers.outbound.SERVICE + parts.path

		try:
			with helpers.outbound.direct.open(url, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

