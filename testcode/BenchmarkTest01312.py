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

	@app.route('/benchmark/deserialization-00/BenchmarkTest01312', methods=['GET'])
	def BenchmarkTest01312_get():
		return BenchmarkTest01312_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01312', methods=['POST'])
	def BenchmarkTest01312_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01312' in request.files:
			param = request.files['BenchmarkTest01312'].read().decode('utf-8')

		map1312 = {}
		map1312['keyA-1312'] = 'a-Value'
		map1312['keyB-1312'] = param
		map1312['keyC'] = 'another-Value'
		bar = map1312['keyB-1312']

		import yaml

		try:
			yobj = yaml.safe_load(bar)

			RESPONSE += (
				yobj['text']
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE

