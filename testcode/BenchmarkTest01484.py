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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01484', methods=['GET'])
	def BenchmarkTest01484_get():
		response = make_response(render_template('web/cmdi-00/BenchmarkTest01484.html'))
		response.set_cookie('BenchmarkTest01484', 'ECHOOO',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01484_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01484', methods=['POST'])
	def BenchmarkTest01484_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01484", "noCookieValueSupplied"))

		num = 106
		
		bar = "This should never happen" if (7*42) - num > 200 else param

		import shlex
		import subprocess
		import helpers.utils

		try:
			word = shlex.quote(bar)

			proc = subprocess.run(['sh', '-c', f'echo {word}'], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

