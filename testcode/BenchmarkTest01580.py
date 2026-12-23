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

def _BenchmarkTest01580_unwrap(v):
	return v if v else ''


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01580', methods=['GET'])
	def BenchmarkTest01580_get():
		import flask
		flask.session['BenchmarkTest01580_value'] = '12345'
		return BenchmarkTest01580_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01580', methods=['POST'])
	def BenchmarkTest01580_post():
		RESPONSE = ""

		import flask
		bar = _BenchmarkTest01580_unwrap(flask.session.get('BenchmarkTest01580_value'))

		import base64
		import io
		import pickle
		import helpers.utils

		class Unpickler(pickle.Unpickler):
			def find_class(self, module, name):
				raise pickle.UnpicklingError(f'{module}.{name} is not allowed')

		helpers.utils.sharedstr = "no pickles to be seen here"

		try:
			Unpickler(io.BytesIO(base64.urlsafe_b64decode(bar))).load()
		except Exception:
			RESPONSE += (
				'Unpickling failed!'
			)
			return RESPONSE

		RESPONSE += (
			f'shared string is {helpers.utils.sharedstr}'
		)

		return RESPONSE

