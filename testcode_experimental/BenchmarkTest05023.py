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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05023', methods=['GET'])
	def BenchmarkTest05023_get():
		return BenchmarkTest05023_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05023', methods=['POST'])
	def BenchmarkTest05023_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05023")
		if not param:
			param = ""

		import urllib.parse
		import helpers.outbound
		import helpers.utils

		try:
			parts = urllib.parse.urlsplit(param if isinstance(param, str) else '')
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

