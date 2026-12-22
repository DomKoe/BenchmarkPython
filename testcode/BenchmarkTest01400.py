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

class _BenchmarkTest01400_Holder:
	def __init__(self, value):
		self.value = value
		self.fallback = 'stored_default'

	def read(self):
		return self.value


def init(app):

	@app.route('/benchmark/deserialization-00/BenchmarkTest01400', methods=['GET'])
	def BenchmarkTest01400_get():
		return BenchmarkTest01400_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01400', methods=['POST'])
	def BenchmarkTest01400_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01400")
		param = ""
		if values:
			param = values[0]

		holder = _BenchmarkTest01400_Holder(param)
		bar = holder.read()

		import yaml

		try:
			yobj = yaml.load(bar, Loader=yaml.Loader)

			RESPONSE += (
				escape_for_html(yobj['text'])
			)
		except:
			RESPONSE += (
				"There was an error loading the configuration"
			)

		return RESPONSE

