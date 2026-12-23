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

	@app.route('/benchmark/redirect-00/BenchmarkTest01721', methods=['GET'])
	def BenchmarkTest01721_get():
		return BenchmarkTest01721_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01721', methods=['POST'])
	def BenchmarkTest01721_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01721")
		param = ""
		if values:
			param = values[0]

		def passthrough(function):
			def wrapped(*args):
				return function(*args)
			return wrapped
		
		@passthrough
		def read(value):
			return value
		
		bar = read(param)

		import flask
		import urllib.parse

		try:
			url = urllib.parse.urlparse(bar)
			if url.netloc not in ['google.com'] or url.scheme != 'https':
				RESPONSE += (
					'Invalid URL.'
				)
				return RESPONSE
		except:
			RESPONSE += (
				'Error parsing URL.'
			)
			return RESPONSE

		return flask.redirect(bar)

		return RESPONSE

