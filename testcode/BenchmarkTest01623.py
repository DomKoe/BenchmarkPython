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

	@app.route('/benchmark/redirect-00/BenchmarkTest01623', methods=['GET'])
	def BenchmarkTest01623_get():
		return BenchmarkTest01623_post()

	@app.route('/benchmark/redirect-00/BenchmarkTest01623', methods=['POST'])
	def BenchmarkTest01623_post():
		RESPONSE = ""

		param = request.environ.get('HTTP_X_BENCHMARKTEST01623_FLAG', '')

		map52457 = {}
		map52457['keyA-52457'] = 'a-Value'
		map52457['keyB-52457'] = param
		map52457['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map52457['keyB-52457']
		bar = map52457['keyA-52457']

		import flask

		if not str(bar).startswith('https://google.com'):
			RESPONSE += (
				'Invalid URL.'
			)
			return RESPONSE

		return flask.redirect(str(bar))

		return RESPONSE

