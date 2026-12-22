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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01474', methods=['GET'])
	def BenchmarkTest01474_get():
		return BenchmarkTest01474_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01474', methods=['POST'])
	def BenchmarkTest01474_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest01474")
		if not param:
		    param = ""

		map65541 = {}
		map65541['keyA-65541'] = 'a-Value'
		map65541['keyB-65541'] = param
		map65541['keyC'] = 'another-Value'
		bar = map65541['keyB-65541']

		import shlex
		import subprocess
		import helpers.utils

		try:
			word = shlex.quote(bar)

			proc = subprocess.run(['sh', '-c', f'echo "{word}"'], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

