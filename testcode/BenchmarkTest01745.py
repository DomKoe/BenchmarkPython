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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01745', methods=['GET'])
	def BenchmarkTest01745_get():
		return BenchmarkTest01745_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01745', methods=['POST'])
	def BenchmarkTest01745_post():
		RESPONSE = ""

		param = ""
		for name, value in request.form.items(multi=True):
			if name == "BenchmarkTest01745":
				param = value
				break

		import subprocess
		import helpers.utils

		try:
			proc = subprocess.run(['echo', str(param)], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

