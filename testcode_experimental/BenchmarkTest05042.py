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

	@app.route('/benchmark/ssti-00/BenchmarkTest05042', methods=['GET'])
	def BenchmarkTest05042_get():
		return BenchmarkTest05042_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05042', methods=['POST'])
	def BenchmarkTest05042_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05042")
		if not param:
			param = ""

		possible = "ABC"
		guess = possible[1]
		
		match guess:
			case 'A':
				bar = param
			case 'B':
				bar = 'bob'
			case 'C' | 'D':
				bar = param
			case _:
				bar = 'bob\'s your uncle'

		import flask

		try:
			RESPONSE += flask.render_template_string('{% raw %}' + bar + '{% endraw %}')
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

