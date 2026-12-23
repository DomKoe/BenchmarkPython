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

	@app.route('/benchmark/csvi-00/BenchmarkTest05177', methods=['GET'])
	def BenchmarkTest05177_get():
		return BenchmarkTest05177_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05177', methods=['POST'])
	def BenchmarkTest05177_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05177")
		if not param:
			param = ""

		num = 106
		
		bar = "This should never happen" if (7*42) - num > 200 else param

		import csv
		import io
		import flask

		entry = str(bar)
		if entry.startswith('='):
			entry = "'" + entry
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

