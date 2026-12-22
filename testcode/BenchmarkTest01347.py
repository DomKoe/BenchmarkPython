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

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01347', methods=['GET'])
	def BenchmarkTest01347_get():
		import flask
		flask.session['BenchmarkTest01347_value'] = request.headers.get('BenchmarkTest01347', '')
		return BenchmarkTest01347_post()

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01347', methods=['POST'])
	def BenchmarkTest01347_post():
		RESPONSE = ""

		import flask
		param = flask.session.get('BenchmarkTest01347_value', '')

		map1347 = {}
		map1347['keyA-1347'] = 'a-Value'
		map1347['keyB-1347'] = param
		map1347['keyC'] = 'another-Value'
		bar = map1347['keyB-1347']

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

