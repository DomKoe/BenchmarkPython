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

	@app.route('/benchmark/xpathi-00/BenchmarkTest01352', methods=['GET'])
	def BenchmarkTest01352_get():
		import flask
		flask.session['BenchmarkTest01352_value'] = request.headers.get('BenchmarkTest01352', '')
		return BenchmarkTest01352_post()

	@app.route('/benchmark/xpathi-00/BenchmarkTest01352', methods=['POST'])
	def BenchmarkTest01352_post():
		RESPONSE = ""

		import flask
		param = flask.session.get('BenchmarkTest01352_value', '')

		import configparser
		
		bar = 'safe!'
		conf1352 = configparser.ConfigParser()
		conf1352.add_section('section1352')
		conf1352.set('section1352', 'keyA-1352', 'a-Value')
		conf1352.set('section1352', 'keyB-1352', param)
		bar = conf1352.get('section1352', 'keyB-1352')

		import lxml.etree
		import helpers.utils

		try:
			fd = open(f'{helpers.utils.RES_DIR}/employees.xml', 'rb')
			root = lxml.etree.parse(fd)
			query = f'/Employees/Employee[@emplid=$name]'
			nodes = root.xpath(query, name=bar)
			node_strings = []
			for node in nodes:
				node_strings.append(' '.join([e.text for e in node]))

			RESPONSE += (
				f'Your XPATH query results are: <br>[ {', '.join(node_strings)} ]'
			)
		except:
			RESPONSE += (
				f'Error parsing XPath Query: \'{escape_for_html(query)}\''
			)

		return RESPONSE

