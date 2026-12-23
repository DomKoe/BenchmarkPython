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

	@app.route('/benchmark/redirect-00/BenchmarkTest01617', methods=['GET'])
	def BenchmarkTest01617_get():
		return BenchmarkTest01617_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01617', methods=['POST'])
	def BenchmarkTest01617_post():
		RESPONSE = ""

		parts = request.path.split("/")
		param = parts[1]
		if not param:
			param = ""

		string72004 = 'help'
		string72004 += param
		string72004 += 'snapes on a plane'
		bar = string72004[4:-17]

		import flask
		import urllib.parse

		return flask.redirect('/benchmark/' + urllib.parse.quote(str(bar)))

		return RESPONSE

