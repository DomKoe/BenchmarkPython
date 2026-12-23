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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01561', methods=['GET'])
	def BenchmarkTest01561_get():
		return BenchmarkTest01561_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01561', methods=['POST'])
	def BenchmarkTest01561_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01561', '')

		map61748 = {}
		map61748['keyA-61748'] = 'a-Value'
		map61748['keyB-61748'] = param
		map61748['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map61748['keyB-61748']
		bar = map61748['keyA-61748']

		import subprocess
		import helpers.utils

		if ';' in str(bar):
			RESPONSE += (
				'Invalid input.'
			)
			return RESPONSE

		try:
			proc = subprocess.run(f'echo {bar}', shell=True, capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

