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

	@app.route('/benchmark/xxe-00/BenchmarkTest01679', methods=['GET'])
	def BenchmarkTest01679_get():
		return BenchmarkTest01679_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01679', methods=['POST'])
	def BenchmarkTest01679_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01679")
		param = ""
		if values:
			param = values[0]

		def produced():
			yield 'safe'
			yield param
		
		values = produced()
		next(values)
		bar = next(values)

		from lxml import etree

		text = bar
		if not isinstance(text, str) or 'SYSTEM' in text:
			RESPONSE += (
				'SYSTEM entities are not accepted.'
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

