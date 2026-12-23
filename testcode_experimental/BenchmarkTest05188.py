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

	@app.route('/benchmark/csvi-00/BenchmarkTest05188', methods=['GET'])
	def BenchmarkTest05188_get():
		return BenchmarkTest05188_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05188', methods=['POST'])
	def BenchmarkTest05188_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05188")
		if not param:
		    param = ""

		import helpers.ThingFactory
		
		thing = helpers.ThingFactory.createThing()
		bar = thing.doSomething(param)

		import csv
		import io
		import flask

		entry = str(bar)
		if entry.startswith(('=', '+', '-', '@', '\t', '\r')):
			entry = "'" + entry
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

