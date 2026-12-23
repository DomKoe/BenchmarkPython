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

	@app.route('/benchmark/csvi-00/BenchmarkTest05192', methods=['GET'])
	def BenchmarkTest05192_get():
		response = make_response(render_template('web/csvi-00/BenchmarkTest05192.html'))
		response.set_cookie('BenchmarkTest05192', 'User01',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05192_post()

	@app.route('/benchmark/csvi-00/BenchmarkTest05192', methods=['POST'])
	def BenchmarkTest05192_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05192", "noCookieValueSupplied"))

		tmp = param.encode('utf-8').hex()
		bar = bytes.fromhex(tmp).decode('utf-8')

		import csv
		import io
		import flask

		entry = "'" + str(bar)
		output = io.StringIO()
		csv.writer(output).writerow(['name', entry])

		return flask.Response(output.getvalue(), mimetype='text/csv')

