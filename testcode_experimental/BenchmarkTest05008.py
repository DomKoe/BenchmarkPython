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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05008', methods=['GET'])
	def BenchmarkTest05008_get():
		return BenchmarkTest05008_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05008', methods=['POST'])
	def BenchmarkTest05008_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05008', '')

		map5008 = {}
		map5008['keyA-5008'] = 'a-Value'
		map5008['keyB-5008'] = param
		map5008['keyC'] = 'another-Value'
		bar = map5008['keyB-5008']

		import http.client
		import helpers.utils

		try:
			conn = http.client.HTTPConnection(bar, timeout=3)
			conn.request('GET', '/status')
			content = conn.getresponse().read(200).decode('utf-8', 'replace')
			conn.close()
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

