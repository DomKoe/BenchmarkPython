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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01242', methods=['GET'])
	def BenchmarkTest01242_get():
		import flask
		flask.session['BenchmarkTest01242_tainted'] = request.headers.get('BenchmarkTest01242', '')
		flask.session['BenchmarkTest01242_safe'] = '12345'
		return BenchmarkTest01242_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01242', methods=['POST'])
	def BenchmarkTest01242_post():
		RESPONSE = ""

		import flask
		bar = flask.session.get('BenchmarkTest01242_safe', '')

		import os
		import subprocess
		import helpers.utils

		argList = []
		if "Windows" in os.name:
			argList.append("cmd.exe")
			argList.append("-c")
		else:
			argList.append("sh")
			argList.append("-c")
		argList.append(f"echo {bar}")

		proc = subprocess.run(argList, capture_output=True, encoding="utf-8")
		RESPONSE += (
			helpers.utils.commandOutput(proc)
		)

		return RESPONSE

