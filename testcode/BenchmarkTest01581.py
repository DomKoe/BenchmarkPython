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

def _BenchmarkTest01581_prepare(value):
	items = [value, 'amber']
	return items[0]


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01581', methods=['GET'])
	def BenchmarkTest01581_get():
		return BenchmarkTest01581_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01581', methods=['POST'])
	def BenchmarkTest01581_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01581' in request.files:
			param = request.files['BenchmarkTest01581'].read().decode('utf-8')

		bar = _BenchmarkTest01581_prepare(param)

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

