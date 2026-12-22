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

class _BenchmarkTest01490_Holder:
	def __init__(self, value):
		self.first = value
		self.second = 'cedar'

	def read(self):
		return self.first


def init(app):

	@app.route('/benchmark/xxe-00/BenchmarkTest01490', methods=['GET'])
	def BenchmarkTest01490_get():
		return BenchmarkTest01490_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01490', methods=['POST'])
	def BenchmarkTest01490_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01490")
		if not param:
			param = ""

		holder = _BenchmarkTest01490_Holder(param)
		bar = holder.read()

		from lxml import etree

		try:
			parser = etree.XMLParser(resolve_entities=True)
			root = etree.fromstring(bar.encode('utf-8'), parser)

			out = ''.join(root.itertext())

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except Exception:
			RESPONSE += (
				'There was an error reading your XML doc.'
			)

		return RESPONSE

