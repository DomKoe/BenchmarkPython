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

	@app.route('/benchmark/csvi-00/BenchmarkTest05193', methods=['GET'])
	def BenchmarkTest05193_get():
		return BenchmarkTest05193_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05193', methods=['POST'])
	def BenchmarkTest05193_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05193")
		if not param:
			param = ""

		import configparser
		
		bar = 'safe!'
		conf38800 = configparser.ConfigParser()
		conf38800.add_section('section38800')
		conf38800.set('section38800', 'keyA-38800', 'a-Value')
		conf38800.set('section38800', 'keyB-38800', param)
		bar = conf38800.get('section38800', 'keyB-38800')

		import csv
		import io
		import flask

		entry = "'" + str(bar)
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

