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

	@app.route('/benchmark/codeinj-00/BenchmarkTest01564', methods=['GET'])
	def BenchmarkTest01564_get():
		return BenchmarkTest01564_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01564', methods=['POST'])
	def BenchmarkTest01564_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01564")
		param = ""
		if values:
			param = values[0]

		import configparser
		
		bar = 'safe!'
		conf27970 = configparser.ConfigParser()
		conf27970.add_section('section27970')
		conf27970.set('section27970', 'keyA-27970', 'a-Value')
		conf27970.set('section27970', 'keyB-27970', param)
		bar = conf27970.get('section27970', 'keyB-27970')

		import ast
		from helpers.utils import escape_for_html

		try:
			parsed = ast.literal_eval(bar)
			RESPONSE += (
				f'Parsed value: {escape_for_html(str(parsed))}'
			)
		except (ValueError, SyntaxError, TypeError, MemoryError, RecursionError):
			RESPONSE += (
				'Not a Python literal.'
			)

		return RESPONSE

