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

	@app.route('/benchmark/deserialization-00/BenchmarkTest01344', methods=['GET'])
	def BenchmarkTest01344_get():
		import flask
		flask.session['BenchmarkTest01344_value'] = request.headers.get('BenchmarkTest01344', '')
		return BenchmarkTest01344_post()

	@app.route('/benchmark/deserialization-00/BenchmarkTest01344', methods=['POST'])
	def BenchmarkTest01344_post():
		RESPONSE = ""

		import flask
		param = flask.session.get('BenchmarkTest01344_value', '')

		bar = "This should never happen"
		if 'should' in bar:
			bar = param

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

