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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05095', methods=['GET'])
	def BenchmarkTest05095_get():
		return BenchmarkTest05095_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05095', methods=['POST'])
	def BenchmarkTest05095_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05095', '')

		bar = param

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

