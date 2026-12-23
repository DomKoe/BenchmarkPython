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

	@app.route('/benchmark/xxe-00/BenchmarkTest01660', methods=['GET'])
	def BenchmarkTest01660_get():
		return BenchmarkTest01660_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01660', methods=['POST'])
	def BenchmarkTest01660_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_query_parameter("BenchmarkTest01660")
		if not param:
			param = ""

		import configparser
		
		bar = 'safe!'
		conf38472 = configparser.ConfigParser()
		conf38472.add_section('section38472')
		conf38472.set('section38472', 'keyA-38472', 'a-Value')
		conf38472.set('section38472', 'keyB-38472', param)
		bar = conf38472.get('section38472', 'keyB-38472')

		from lxml import etree

		text = bar
		if not isinstance(text, str) or '<!DOCTYPE' in text:
			RESPONSE += (
				'DTDs are not accepted.'
			)
			return RESPONSE

		try:
			parser = etree.XMLParser(resolve_entities=True)
			root = etree.fromstring(text.encode('utf-8'), parser)

			out = ''.join(root.itertext())

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except Exception:
			RESPONSE += (
				'There was an error reading your XML doc.'
			)

		return RESPONSE

