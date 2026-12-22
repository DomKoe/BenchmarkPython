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

	@app.route('/benchmark/trustbound-00/BenchmarkTest01525', methods=['GET'])
	def BenchmarkTest01525_get():
		response = make_response(render_template('web/trustbound-00/BenchmarkTest01525.html'))
		response.set_cookie('BenchmarkTest01525', 'my-user-id',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01525_post()

	@app.route('/benchmark/trustbound-00/BenchmarkTest01525', methods=['POST'])
	def BenchmarkTest01525_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01525", "noCookieValueSupplied"))

		bar = ""
		if param:
			lst = []
			lst.append('safe')
			lst.append(param)
			lst.append('moresafe')
			lst.pop(0)
			bar = lst[0]

		import flask

		flask.g.nickname = bar
		flask.session['visited'] = 'yes'

		RESPONSE += (
			f'Hello {escape_for_html(str(flask.g.nickname))}'
		)

		return RESPONSE

