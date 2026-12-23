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

	@app.route('/benchmark/xss-00/BenchmarkTest01747', methods=['GET'])
	def BenchmarkTest01747_get():
		return BenchmarkTest01747_post()

	@app.route('/benchmark/xss-00/BenchmarkTest01747', methods=['POST'])
	def BenchmarkTest01747_post():
		RESPONSE = ""

		import urllib.parse

		fields = urllib.parse.parse_qs(request.get_data(as_text=True))
		param = fields.get("BenchmarkTest01747", [""])[0]

		def capture(value, other):
			def read():
				return other
			return read
		
		bar = capture(param, 'safe')()

		dict = {}
		dict['bar'] = bar
		dict['otherarg'] = 'this is it'
		RESPONSE += (
			'bar is \'{0[bar]}\' and otherarg is \'{0[otherarg]}\''.format(dict)
		)

		return RESPONSE

