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

	@app.route('/benchmark/ssti-00/BenchmarkTest05054', methods=['GET'])
	def BenchmarkTest05054_get():
		return BenchmarkTest05054_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05054', methods=['POST'])
	def BenchmarkTest05054_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05054")
		param = ""
		if values:
			param = values[0]

		string5054 = 'help'
		string5054 += param
		string5054 += 'snapes on a plane'
		bar = string5054[4:-17]

		import string
		import markupsafe

		try:
			RESPONSE += string.Template('<p>Hello $name</p>').substitute(name=markupsafe.escape(bar))
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

