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

def _BenchmarkTest05025_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/ssrf-00/BenchmarkTest05025', methods=['GET'])
	def BenchmarkTest05025_get():
		return BenchmarkTest05025_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05025', methods=['POST'])
	def BenchmarkTest05025_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest05025")
		if not param:
			param = ""

		bar = _BenchmarkTest05025_prepare(param)

		import urllib.parse
		import helpers.outbound
		import helpers.utils

		if not isinstance(bar, str):
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			query = urllib.parse.quote(bar, safe='')
			with helpers.outbound.direct.open(helpers.outbound.SERVICE + '/lookup?q=' + query, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

