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

	@app.route('/benchmark/codeinj-00/BenchmarkTest01309', methods=['GET'])
	def BenchmarkTest01309_get():
		return BenchmarkTest01309_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01309', methods=['POST'])
	def BenchmarkTest01309_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01309' in request.files:
			param = request.files['BenchmarkTest01309'].read().decode('utf-8')

		bar = "This should never happen"
		if 'should' in bar:
			bar = param

		try:
			RESPONSE += (
				eval(bar)
			)
		except:
			RESPONSE += (
				f'Error evaluating expression \'{escape_for_html(bar)}\''
			)

		return RESPONSE

