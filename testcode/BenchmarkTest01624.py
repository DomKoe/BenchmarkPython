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

	@app.route('/benchmark/securecookie-00/BenchmarkTest01624', methods=['GET'])
	def BenchmarkTest01624_get():
		return BenchmarkTest01624_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01624', methods=['POST'])
	def BenchmarkTest01624_post():
		RESPONSE = ""

		parts = request.path.split("/")
		param = parts[1]
		if not param:
			param = ""

		map22038 = {}
		map22038['keyA-22038'] = 'a-Value'
		map22038['keyB-22038'] = param
		map22038['keyC'] = 'another-Value'
		bar = map22038['keyB-22038']

		from flask import make_response
		import http.cookies
		import io
		import helpers.utils

		input = ''
		if isinstance(bar, str):
			input = bar.encode('utf-8')
		elif isinstance(bar, io.IOBase):
			input = bar.read(1000)

		cookie = 'SomeCookie'
		value = input.decode('utf-8')

		RESPONSE += (
			f'Created cookie: \'{cookie}\' with value \'{helpers.utils.escape_for_html(value)}\' and the Secure flag set.'
		)

		RESPONSE = make_response(RESPONSE)
		jar = http.cookies.SimpleCookie()
		jar[cookie] = value
		jar[cookie]['path'] = request.path
		jar[cookie]['httponly'] = True
		jar[cookie]['secure'] = True
		header = jar[cookie].OutputString()
		try:
			header.encode('latin-1')
		except UnicodeEncodeError:
			return 'The value cannot be sent in a header.'
		RESPONSE.headers.add('Set-Cookie', header)

		return RESPONSE

