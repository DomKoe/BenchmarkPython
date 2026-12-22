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

	@app.route('/benchmark/ssti-00/BenchmarkTest05043', methods=['GET'])
	def BenchmarkTest05043_get():
		response = make_response(render_template('web/ssti-00/BenchmarkTest05043.html'))
		response.set_cookie('BenchmarkTest05043', 'SafeText',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05043_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05043', methods=['POST'])
	def BenchmarkTest05043_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05043", "noCookieValueSupplied"))

		map5043 = {}
		map5043['keyA-5043'] = 'a-Value'
		map5043['keyB-5043'] = param
		map5043['keyC'] = 'another-Value'
		bar = map5043['keyB-5043']

		import flask

		try:
			RESPONSE += flask.render_template_string('<p>Hello {{ name }}</p>', name=bar)
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

