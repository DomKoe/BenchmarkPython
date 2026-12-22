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

class _BenchmarkTest05038_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/ssti-00/BenchmarkTest05038', methods=['GET'])
	def BenchmarkTest05038_get():
		return BenchmarkTest05038_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05038', methods=['POST'])
	def BenchmarkTest05038_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05038")
		param = ""
		if values:
			param = values[0]

		holder = _BenchmarkTest05038_Holder(param)
		bar = holder.read()

		import flask

		try:
			text = bar.replace('{{', '').replace('}}', '')
			RESPONSE += flask.render_template_string('<p>Hello ' + text + '</p>')
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

