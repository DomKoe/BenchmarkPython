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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01523', methods=['GET'])
	def BenchmarkTest01523_get():
		return BenchmarkTest01523_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01523', methods=['POST'])
	def BenchmarkTest01523_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01523', '')

		map21242 = {}
		map21242['keyA-21242'] = 'a-Value'
		map21242['keyB-21242'] = param
		map21242['keyC'] = 'another-Value'
		bar = map21242['keyB-21242']

		import flask

		flask.g.nickname = bar
		flask.session['visited'] = 'yes'

		RESPONSE += (
			f'Hello {escape_for_html(str(flask.g.nickname))}'
		)

		return RESPONSE

