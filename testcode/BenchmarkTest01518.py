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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01518', methods=['GET'])
	def BenchmarkTest01518_get():
		return BenchmarkTest01518_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01518', methods=['POST'])
	def BenchmarkTest01518_post():
		RESPONSE = ""

		import urllib.parse
		
		query_string = request.query_string.decode('utf-8')
		paramLoc = query_string.find("BenchmarkTest01518" + '=')
		if paramLoc == -1:
			return f"request.query_string did not contain expected parameter \'{"BenchmarkTest01518"}\'."
		param = query_string[paramLoc + len("BenchmarkTest01518") + 1:]
		ampLoc = param.find('&')
		if ampLoc != -1:
			param = param[:ampLoc]
		
		param = urllib.parse.unquote_plus(param)

		string23880 = ''
		data12 = ''
		copy = string23880
		string23880 = ''
		string23880 += param
		copy += 'SomeOKString'
		bar = copy

		import flask
		import html

		flask.session['nickname'] = html.escape(str(bar))

		RESPONSE += (
			'Item: \'nickname\' saved in session.'
		)

		return RESPONSE

