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

	@app.route('/benchmark/securecookie-00/BenchmarkTest01626', methods=['GET'])
	def BenchmarkTest01626_get():
		return BenchmarkTest01626_post()

	@app.route('/benchmark/securecookie-00/BenchmarkTest01626', methods=['POST'])
	def BenchmarkTest01626_post():
		RESPONSE = ""

		import urllib.parse
		
		query_string = request.query_string.decode('utf-8')
		paramLoc = query_string.find("BenchmarkTest01626" + '=')
		if paramLoc == -1:
			return f"request.query_string did not contain expected parameter \'{"BenchmarkTest01626"}\'."
		param = query_string[paramLoc + len("BenchmarkTest01626") + 1:]
		ampLoc = param.find('&')
		if ampLoc != -1:
			param = param[:ampLoc]
		
		param = urllib.parse.unquote_plus(param)

		import base64
		tmp = base64.b64encode(param.encode('utf-8'))
		bar = base64.b64decode(tmp).decode('utf-8')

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

