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

	@app.route('/benchmark/codeinj-00/BenchmarkTest01342', methods=['GET'])
	def BenchmarkTest01342_get():
		import flask
		flask.session['BenchmarkTest01342_value'] = request.headers.get('BenchmarkTest01342', '')
		return BenchmarkTest01342_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01342', methods=['POST'])
	def BenchmarkTest01342_post():
		RESPONSE = ""

		import flask
		param = flask.session.get('BenchmarkTest01342_value', '')

		map1342 = {}
		map1342['keyA-1342'] = 'a-Value'
		map1342['keyB-1342'] = param
		map1342['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map1342['keyB-1342']
		bar = map1342['keyA-1342']

		try:
			exec(bar)
		except:
			RESPONSE += (
				f'Error executing statement \'{escape_for_html(bar)}\''
			)

		return RESPONSE

