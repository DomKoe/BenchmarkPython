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

class _BenchmarkTest01774_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/securecookie-00/BenchmarkTest01774', methods=['GET'])
	def BenchmarkTest01774_get():
		return BenchmarkTest01774_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01774', methods=['POST'])
	def BenchmarkTest01774_post():
		RESPONSE = ""

		param = ""
		headers = request.headers.getlist("Referer")
		
		if headers:
			param = headers[0]

		holder = _BenchmarkTest01774_Holder(param)
		bar = holder.read()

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

