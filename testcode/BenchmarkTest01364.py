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

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01364', methods=['GET'])
	def BenchmarkTest01364_get():
		return BenchmarkTest01364_post()

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01364', methods=['POST'])
	def BenchmarkTest01364_post():
		RESPONSE = ""

		param = request.environ.get('HTTP_X_BENCHMARKTEST01364_FLAG', '')

		map1364 = {}
		map1364['keyA-1364'] = 'a-Value'
		map1364['keyB-1364'] = param
		map1364['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map1364['keyB-1364']
		bar = map1364['keyA-1364']

		import pathlib
		import helpers.utils

		try:
			testfiles = pathlib.Path(helpers.utils.TESTFILES_DIR)
			p = testfiles / bar
			RESPONSE += (
				f'The beginning of file: \'{escape_for_html(str(p))}\' is:\n\n'
				f'{escape_for_html(p.read_text()[:1000])}'
			)
		except OSError as e:
			RESPONSE += (
				f'Problem reading from file \'{escape_for_html(bar)}\': '
				f'{escape_for_html(e.strerror)}'
			)

		return RESPONSE

