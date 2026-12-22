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

	@app.route('/benchmark/ssti-00/BenchmarkTest05046', methods=['GET'])
	def BenchmarkTest05046_get():
		return BenchmarkTest05046_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05046', methods=['POST'])
	def BenchmarkTest05046_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05046")
		param = ""
		if values:
			param = values[0]

		import jinja2

		try:
			RESPONSE += jinja2.Environment(autoescape=True).from_string('<p>Hello {{ value }}</p>').render(value=param)
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

