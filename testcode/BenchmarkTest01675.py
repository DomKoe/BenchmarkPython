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

	@app.route('/benchmark/xss-00/BenchmarkTest01675', methods=['GET'])
	def BenchmarkTest01675_get():
		return BenchmarkTest01675_post()

	@app.route('/benchmark/xss-00/BenchmarkTest01675', methods=['POST'])
	def BenchmarkTest01675_post():
		RESPONSE = ""

		param = request.headers.get("BenchmarkTest01675")
		if not param:
		    param = ""

		import configparser
		
		bar = 'safe!'
		conf46586 = configparser.ConfigParser()
		conf46586.add_section('section46586')
		conf46586.set('section46586', 'keyA-46586', 'a_Value')
		conf46586.set('section46586', 'keyB-46586', param)
		bar = conf46586.get('section46586', 'keyA-46586')

		import html

		RESPONSE += f'<input name="search" value={html.escape(str(bar))}>'

		return RESPONSE

