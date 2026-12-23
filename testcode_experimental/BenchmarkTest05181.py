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

	@app.route('/benchmark/csvi-00/BenchmarkTest05181', methods=['GET'])
	def BenchmarkTest05181_get():
		return BenchmarkTest05181_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05181', methods=['POST'])
	def BenchmarkTest05181_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05181")
		param = ""
		if values:
			param = values[0]

		bar = ""
		if param:
			lst = []
			lst.append('safe')
			lst.append(param)
			lst.append('moresafe')
			lst.pop(0)
			bar = lst[0]

		import csv
		import io
		import flask

		entry = str(bar).lstrip('=')
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

