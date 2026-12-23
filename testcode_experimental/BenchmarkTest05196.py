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

	@app.route('/benchmark/csvi-00/BenchmarkTest05196', methods=['GET'])
	def BenchmarkTest05196_get():
		return BenchmarkTest05196_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05196', methods=['POST'])
	def BenchmarkTest05196_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05196")
		param = ""
		if values:
			param = values[0]

		def passthrough(function):
			def wrapped(*args):
				return function(*args)
			return wrapped
		
		@passthrough
		def read(value):
			return value
		
		bar = read(param)

		import csv
		import io
		import flask

		entry = 'Search: ' + str(bar)
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

