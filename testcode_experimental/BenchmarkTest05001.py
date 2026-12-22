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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05001', methods=['GET'])
	def BenchmarkTest05001_get():
		return BenchmarkTest05001_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05001', methods=['POST'])
	def BenchmarkTest05001_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest05001")
		if not param:
			param = ""

		bar = param

		import urllib.request
		import helpers.utils

		try:
			with urllib.request.urlopen(bar, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

