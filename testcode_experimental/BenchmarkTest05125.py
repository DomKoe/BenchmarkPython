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

	@app.route('/benchmark/loginjection-00/BenchmarkTest05125', methods=['GET'])
	def BenchmarkTest05125_get():
		return BenchmarkTest05125_post()

	@app.route('/benchmark/loginjection-00/BenchmarkTest05125', methods=['POST'])
	def BenchmarkTest05125_post():
		RESPONSE = ""

		data = request.get_json(silent=True) or {}
		param = data.get('BenchmarkTest05125', '')

		import configparser
		
		bar = 'safe!'
		conf30279 = configparser.ConfigParser()
		conf30279.add_section('section30279')
		conf30279.set('section30279', 'keyA-30279', 'a-Value')
		conf30279.set('section30279', 'keyB-30279', param)
		bar = conf30279.get('section30279', 'keyB-30279')

		import helpers.audit

		helpers.audit.logger.info('Search: ' + str(bar))
		RESPONSE += 'Entry logged.'

		return RESPONSE

