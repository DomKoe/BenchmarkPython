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

	@app.route('/benchmark/codeinj-00/BenchmarkTest01713', methods=['GET'])
	def BenchmarkTest01713_get():
		return BenchmarkTest01713_post()

	@app.route('/benchmark/codeinj-00/BenchmarkTest01713', methods=['POST'])
	def BenchmarkTest01713_post():
		RESPONSE = ""

		param = request.form.get("BenchmarkTest01713")
		if not param:
			param = ""

		pairs = [('a', 'safe'), ('b', param)]
		bar = [item for label, item in pairs if label == 'a'][0]

		from helpers.utils import escape_for_html

		try:
			result = eval(bar, {'__builtins__': {}})
			RESPONSE += (
				f'Result: {escape_for_html(str(result))}'
			)
		except Exception:
			RESPONSE += (
				'Error evaluating expression'
			)

		return RESPONSE

