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

def _BenchmarkTest01735_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/codeinj-00/BenchmarkTest01735', methods=['GET'])
	def BenchmarkTest01735_get():
		return BenchmarkTest01735_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01735', methods=['POST'])
	def BenchmarkTest01735_post():
		RESPONSE = ""

		param = request.values.get("BenchmarkTest01735")
		if not param:
			param = ""

		bar = _BenchmarkTest01735_prepare(param)

		try:
			RESPONSE += (
				eval(bar)
			)
		except:
			RESPONSE += (
				f'Error evaluating expression \'{escape_for_html(bar)}\''
			)

		return RESPONSE

