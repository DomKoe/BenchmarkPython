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

def _BenchmarkTest01374_relay(value):
	parts = {'input': value, 'other': 'unused'}
	return parts['input']


def init(app):

	@app.route('/benchmark/cmdi-00/BenchmarkTest01374', methods=['GET'])
	def BenchmarkTest01374_get():
		return BenchmarkTest01374_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01374', methods=['POST'])
	def BenchmarkTest01374_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01374")
		if not param:
			param = ""

		bar = _BenchmarkTest01374_relay(param)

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

