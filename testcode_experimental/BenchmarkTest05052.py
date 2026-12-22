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

	@app.route('/benchmark/ssti-00/BenchmarkTest05052', methods=['GET'])
	def BenchmarkTest05052_get():
		return BenchmarkTest05052_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05052', methods=['POST'])
	def BenchmarkTest05052_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05052")
		if not param:
		    param = ""

		map5052 = {}
		map5052['keyA-5052'] = 'a-Value'
		map5052['keyB-5052'] = param
		map5052['keyC'] = 'another-Value'
		bar = map5052['keyB-5052']

		import string
		import markupsafe

		try:
			RESPONSE += string.Template('<p>Hello $name</p>').substitute(name=markupsafe.escape(bar))
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

