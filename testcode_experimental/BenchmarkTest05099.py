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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05099', methods=['GET'])
	def BenchmarkTest05099_get():
		response = make_response(render_template('web/ssrf-00/BenchmarkTest05099.html'))
		response.set_cookie('BenchmarkTest05099', 'http://127.0.0.1:5000/status',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05099_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05099', methods=['POST'])
	def BenchmarkTest05099_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05099", "noCookieValueSupplied"))

		bar = "This should never happen"
		if 'should' in bar:
			bar = param

		import urllib.parse
		import urllib.request
		import helpers.utils

		address = str(bar)
		try:
			host = urllib.parse.urlsplit(address).hostname
		except ValueError:
			host = None
		if host != '127.0.0.1':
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

