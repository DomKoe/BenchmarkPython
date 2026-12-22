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

	@app.route('/benchmark/ssti-00/BenchmarkTest05036', methods=['GET'])
	def BenchmarkTest05036_get():
		return BenchmarkTest05036_post()

	@app.route('/benchmark/ssti-00/BenchmarkTest05036', methods=['POST'])
	def BenchmarkTest05036_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest05036")
		if not param:
		    param = ""

		import configparser
		
		bar = 'safe!'
		conf5036 = configparser.ConfigParser()
		conf5036.add_section('section5036')
		conf5036.set('section5036', 'keyA-5036', 'a_Value')
		conf5036.set('section5036', 'keyB-5036', param)
		bar = conf5036.get('section5036', 'keyA-5036')

		import jinja2

		try:
			RESPONSE += jinja2.Template(bar).render()
		except Exception:
			RESPONSE += 'Template failed.'

		return RESPONSE

