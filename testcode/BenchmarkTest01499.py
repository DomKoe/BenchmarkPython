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

	@app.route('/benchmark/xxe-00/BenchmarkTest01499', methods=['GET'])
	def BenchmarkTest01499_get():
		response = make_response(render_template('web/xxe-00/BenchmarkTest01499.html'))
		response.set_cookie('BenchmarkTest01499', '%3Ct%3Ehello%3C%2Ft%3E',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01499_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01499', methods=['POST'])
	def BenchmarkTest01499_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01499", "noCookieValueSupplied"))

		num = 106
		
		bar = "This should never happen" if (7*42) - num > 200 else param

		import xml.etree.ElementTree

		try:
			root = xml.etree.ElementTree.fromstring(bar)

			out = ''.join(root.itertext())

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except Exception:
			RESPONSE += (
				'There was an error reading your XML doc.'
			)

		return RESPONSE

