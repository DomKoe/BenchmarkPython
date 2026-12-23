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

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01613', methods=['GET'])
	def BenchmarkTest01613_get():
		return BenchmarkTest01613_post()

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01613', methods=['POST'])
	def BenchmarkTest01613_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01613")
		param = ""
		if values:
			param = values[0]

		import configparser
		
		bar = 'safe!'
		conf41298 = configparser.ConfigParser()
		conf41298.add_section('section41298')
		conf41298.set('section41298', 'keyA-41298', 'a_Value')
		conf41298.set('section41298', 'keyB-41298', param)
		bar = conf41298.get('section41298', 'keyA-41298')

		import helpers.utils

		fileName = None
		fd = None

		try:
			name = str(bar).replace('../', '')
			fileName = f'{helpers.utils.TESTFILES_DIR}/{name}'
			fd = open(fileName, 'rb')
			RESPONSE += (
				f'The beginning of file: \'{escape_for_html(fileName)}\' is:\n\n'
				f'{escape_for_html(fd.read(1000).decode('utf-8'))}'
			)
		except (IOError, ValueError) as e:
			RESPONSE += (
				f'Problem reading from file \'{escape_for_html(fileName)}\': '
				f'{escape_for_html(str(e))}'
			)
		finally:
			try:
				if fd is not None:
					fd.close()
			except IOError:
				pass # "// we tried..."

		return RESPONSE

