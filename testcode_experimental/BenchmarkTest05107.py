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

	@app.route('/benchmark/ssti-00/BenchmarkTest05107', methods=['GET'])
	def BenchmarkTest05107_get():
		response = make_response(render_template('web/ssti-00/BenchmarkTest05107.html'))
		response.set_cookie('BenchmarkTest05107', 'SafeText',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05107_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05107', methods=['POST'])
	def BenchmarkTest05107_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05107", "noCookieValueSupplied"))

		map38287 = {}
		map38287['keyA-38287'] = 'a-Value'
		map38287['keyB-38287'] = param
		map38287['keyC'] = 'another-Value'
		bar = map38287['keyB-38287']

		import markupsafe

		try:
			RESPONSE += '<p>Hello {}</p>'.format(markupsafe.escape(str(bar)))
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

