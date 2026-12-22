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

	@app.route('/benchmark/ssti-00/BenchmarkTest05032', methods=['GET'])
	def BenchmarkTest05032_get():
		return BenchmarkTest05032_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05032', methods=['POST'])
	def BenchmarkTest05032_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05032', '')

		string5032 = 'help'
		string5032 += param
		string5032 += 'snapes on a plane'
		bar = string5032[4:-17]

		import jinja2

		try:
			RESPONSE += jinja2.Environment(autoescape=True).from_string(f'<p>Hello {bar}</p>').render()
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

