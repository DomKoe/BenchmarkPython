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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01703', methods=['GET'])
	def BenchmarkTest01703_get():
		return BenchmarkTest01703_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01703', methods=['POST'])
	def BenchmarkTest01703_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest01703")
		param = ""
		if values:
			param = values[0]

		import queue
		waiting = queue.Queue()
		waiting.put('safe')
		waiting.put(param)
		bar = waiting.get()

		import flask
		import html

		flask.session['nickname'] = html.escape(str(bar))

		RESPONSE += (
			'Item: \'nickname\' saved in session.'
		)

		return RESPONSE

