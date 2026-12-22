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

	@app.route('/benchmark/xxe-00/BenchmarkTest01491', methods=['GET'])
	def BenchmarkTest01491_get():
		response = make_response(render_template('web/xxe-00/BenchmarkTest01491.html'))
		response.set_cookie('BenchmarkTest01491', '%3Ct%3Ehello%3C%2Ft%3E',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest01491_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01491', methods=['POST'])
	def BenchmarkTest01491_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest01491", "noCookieValueSupplied"))

		map27079 = {}
		map27079['keyA-27079'] = 'a-Value'
		map27079['keyB-27079'] = param
		map27079['keyC'] = 'another-Value'
		bar = map27079['keyB-27079']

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

