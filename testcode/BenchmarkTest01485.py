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

	@app.route('/benchmark/cmdi-00/BenchmarkTest01485', methods=['GET'])
	def BenchmarkTest01485_get():
		return BenchmarkTest01485_post()

	@app.route('/benchmark/cmdi-00/BenchmarkTest01485', methods=['POST'])
	def BenchmarkTest01485_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest01485', '')

		map56934 = {}
		map56934['keyA-56934'] = 'a-Value'
		map56934['keyB-56934'] = param
		map56934['keyC'] = 'another-Value'
		bar = map56934['keyB-56934']

		import subprocess
		import helpers.utils

		try:
			words = ['sh', '-c', 'echo "$1"', 'sh', bar]

			proc = subprocess.run(words, capture_output=True, encoding="utf-8")
			RESPONSE += (
				helpers.utils.commandOutput(proc)
			)
		except (OSError, TypeError, ValueError):
			RESPONSE += (
				'Problem running the command.'
			)

		return RESPONSE

