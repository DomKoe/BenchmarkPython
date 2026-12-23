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

	@app.route('/benchmark/csvi-00/BenchmarkTest05173', methods=['GET'])
	def BenchmarkTest05173_get():
		return BenchmarkTest05173_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05173', methods=['POST'])
	def BenchmarkTest05173_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05173', '')

		map91156 = {}
		map91156['keyA-91156'] = 'a-Value'
		map91156['keyB-91156'] = param
		map91156['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map91156['keyB-91156']
		bar = map91156['keyA-91156']

		import csv
		import io
		import flask

		entry = str(bar)
		output = io.StringIO()
		csv.writer(output, quoting=csv.QUOTE_ALL).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

