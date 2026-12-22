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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05021', methods=['GET'])
	def BenchmarkTest05021_get():
		return BenchmarkTest05021_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05021', methods=['POST'])
	def BenchmarkTest05021_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest05021")
		param = ""
		if values:
			param = values[0]

		import base64
		tmp = base64.b64encode(param.encode('utf-8'))
		bar = base64.b64decode(tmp).decode('utf-8')

		import helpers.outbound
		import helpers.utils

		pages = [helpers.outbound.SERVICE + '/status', helpers.outbound.SERVICE + '/health']
		if not isinstance(bar, str) or bar not in pages:
			RESPONSE += 'Rejected.'
			return RESPONSE

		url = pages[pages.index(bar)]

		try:
			with helpers.outbound.direct.open(url, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

