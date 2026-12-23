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

	@app.route('/benchmark/deserialization-00/BenchmarkTest01588', methods=['GET'])
	def BenchmarkTest01588_get():
		return BenchmarkTest01588_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01588', methods=['POST'])
	def BenchmarkTest01588_post():
		RESPONSE = ""

		param = request.environ.get('HTTP_X_BENCHMARKTEST01588_FLAG', '')

		string16060 = ''
		data12 = ''
		copy = string16060
		string16060 = ''
		string16060 += param
		copy += 'SomeOKString'
		bar = copy

		import base64
		import io
		import pickle
		import helpers.utils

		class Unpickler(pickle.Unpickler):
			def find_class(self, module, name):
				if module in ('os', 'posix', 'nt', 'subprocess', 'sys'):
					raise pickle.UnpicklingError(f'{module}.{name} is not allowed')
				return super().find_class(module, name)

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

