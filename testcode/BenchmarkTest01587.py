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

	@app.route('/benchmark/deserialization-00/BenchmarkTest01587', methods=['GET'])
	def BenchmarkTest01587_get():
		return BenchmarkTest01587_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01587', methods=['POST'])
	def BenchmarkTest01587_post():
		RESPONSE = ""

		import urllib.parse
		
		query_string = request.query_string.decode('utf-8')
		paramLoc = query_string.find("BenchmarkTest01587" + '=')
		if paramLoc == -1:
			return f"request.query_string did not contain expected parameter \'{"BenchmarkTest01587"}\'."
		param = query_string[paramLoc + len("BenchmarkTest01587") + 1:]
		ampLoc = param.find('&')
		if ampLoc != -1:
			param = param[:ampLoc]
		
		param = urllib.parse.unquote_plus(param)

		import configparser
		
		bar = 'safe!'
		conf65823 = configparser.ConfigParser()
		conf65823.add_section('section65823')
		conf65823.set('section65823', 'keyA-65823', 'a_Value')
		conf65823.set('section65823', 'keyB-65823', param)
		bar = conf65823.get('section65823', 'keyA-65823')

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

