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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01555', methods=['GET'])
	def BenchmarkTest01555_get():
		return BenchmarkTest01555_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01555', methods=['POST'])
	def BenchmarkTest01555_post():
		RESPONSE = ""

		param = ''
		if 'BenchmarkTest01555' in request.files:
			param = request.files['BenchmarkTest01555'].read().decode('utf-8')

		import helpers.ThingFactory
		
		thing = helpers.ThingFactory.createThing()
		bar = thing.doSomething(param)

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

