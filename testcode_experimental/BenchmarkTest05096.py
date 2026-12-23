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

class _BenchmarkTest05096_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/ssrf-00/BenchmarkTest05096', methods=['GET'])
	def BenchmarkTest05096_get():
		return BenchmarkTest05096_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05096', methods=['POST'])
	def BenchmarkTest05096_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest05096")
		if not param:
			param = ""

		holder = _BenchmarkTest05096_Holder(param)
		bar = holder.read()

		import urllib.parse
		import urllib.request
		import helpers.outbound
		import helpers.utils

		try:
			outgoing = urllib.request.Request(helpers.outbound.SERVICE + '/status',
				headers={'X-Note': urllib.parse.quote(str(bar))})
			with helpers.outbound.direct.open(outgoing, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

