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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05133', methods=['GET'])
	def BenchmarkTest05133_get():
		return BenchmarkTest05133_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05133', methods=['POST'])
	def BenchmarkTest05133_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05133")
		if not param:
			param = ""

		import configparser
		
		bar = 'safe!'
		conf37732 = configparser.ConfigParser()
		conf37732.add_section('section37732')
		conf37732.set('section37732', 'keyA-37732', 'a_Value')
		conf37732.set('section37732', 'keyB-37732', param)
		bar = conf37732.get('section37732', 'keyA-37732')

		import helpers.audit

		helpers.audit.logger.info('Search: %s', bar)
		RESPONSE += 'Entry logged.'

		return RESPONSE

