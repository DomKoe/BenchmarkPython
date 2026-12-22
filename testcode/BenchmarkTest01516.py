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

def _BenchmarkTest01516_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/trustbound-00/BenchmarkTest01516', methods=['GET'])
	def BenchmarkTest01516_get():
		return BenchmarkTest01516_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01516', methods=['POST'])
	def BenchmarkTest01516_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest01516")
		if not param:
		    param = ""

		bar = _BenchmarkTest01516_prepare(param)

		import flask

		history = flask.session.get('history', [])
		history.append(bar)
		flask.session['history'] = history

		RESPONSE += (
			f'Items saved in session: {len(history)}'
		)

		return RESPONSE

