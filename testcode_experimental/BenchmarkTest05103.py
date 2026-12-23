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

	@app.route('/benchmark/ssrf-00/BenchmarkTest05103', methods=['GET'])
	def BenchmarkTest05103_get():
		return BenchmarkTest05103_post()

	@app.route('/benchmark/ssrf-00/BenchmarkTest05103', methods=['POST'])
	def BenchmarkTest05103_post():
		RESPONSE = ""

		values = request.args.getlist("BenchmarkTest05103")
		param = ""
		if values:
			param = values[0]

		import configparser
		
		bar = 'safe!'
		conf41574 = configparser.ConfigParser()
		conf41574.add_section('section41574')
		conf41574.set('section41574', 'keyA-41574', 'a_Value')
		conf41574.set('section41574', 'keyB-41574', param)
		bar = conf41574.get('section41574', 'keyA-41574')

		import urllib.parse
		import urllib.request
		import helpers.utils

		address = str(bar)
		try:
			host = urllib.parse.urlsplit(address).hostname
		except ValueError:
			host = None
		if host != '127.0.0.1':
			RESPONSE += 'Rejected.'
			return RESPONSE

		try:
			with urllib.request.urlopen(address, timeout=3) as answer:
				content = answer.read(200).decode('utf-8', 'replace')
		except Exception:
			RESPONSE += 'Request failed.'
			return RESPONSE

		RESPONSE += helpers.utils.escape_for_html(content)

		return RESPONSE

