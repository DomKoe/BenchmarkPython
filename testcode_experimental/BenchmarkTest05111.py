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

	@app.route('/benchmark/ssti-00/BenchmarkTest05111', methods=['GET'])
	def BenchmarkTest05111_get():
		return BenchmarkTest05111_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05111', methods=['POST'])
	def BenchmarkTest05111_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05111")
		if not param:
			param = ""

		string94859 = ''
		data12 = ''
		copy = string94859
		string94859 = ''
		string94859 += param
		copy += 'SomeOKString'
		bar = copy

		import flask

		if '{{' in str(bar):
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			RESPONSE += flask.render_template_string('<p>Hello ' + str(bar) + '</p>')
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

