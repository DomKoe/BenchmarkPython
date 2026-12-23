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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01554', methods=['GET'])
	def BenchmarkTest01554_get():
		return BenchmarkTest01554_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01554', methods=['POST'])
	def BenchmarkTest01554_post():
		RESPONSE = ""

		param = ""
		for name in request.form.keys():
			if "BenchmarkTest01554" in request.form.getlist(name):
				param = name
				break

		superstring = f'67295{param}abcd'
		bar = superstring[len('67295'):len(superstring)-5]

		import subprocess
		import helpers.utils

		try:
			proc = subprocess.run(['echo', str(bar)], capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

