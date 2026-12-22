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

def _BenchmarkTest01388_label(value):
	seen = [value]
	seen.append('fixed_label')
	return seen[-1]


def init(app):

	@app.route('/benchmark/trustbound-00/BenchmarkTest01388', methods=['GET'])
	def BenchmarkTest01388_get():
		return BenchmarkTest01388_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01388', methods=['POST'])
	def BenchmarkTest01388_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01388")
		if not param:
			param = ""

		bar = _BenchmarkTest01388_label(param)

		import flask

		flask.session['userid'] = bar

		RESPONSE += (
			f'Item: \'userid\' with value \'{escape_for_html(bar)}'
			'\'saved in session.'
		)

		return RESPONSE

