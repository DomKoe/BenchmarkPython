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

class _BenchmarkTest05091_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/ssti-00/BenchmarkTest05091', methods=['GET'])
	def BenchmarkTest05091_get():
		return BenchmarkTest05091_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05091', methods=['POST'])
	def BenchmarkTest05091_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05091', '')

		holder = _BenchmarkTest05091_Holder(param)
		bar = holder.read()

		import flask
		import markupsafe

		if not isinstance(bar, str) or '{' in bar:
			RESPONSE += 'Rejected.'
			return RESPONSE

		text = str(markupsafe.escape(bar))
		RESPONSE += flask.render_template_string('<p>Hello ' + text + '</p>')

		return RESPONSE

