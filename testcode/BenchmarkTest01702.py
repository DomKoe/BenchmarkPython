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

	@app.route('/benchmark/xxe-00/BenchmarkTest01702', methods=['GET'])
	def BenchmarkTest01702_get():
		return BenchmarkTest01702_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01702', methods=['POST'])
	def BenchmarkTest01702_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01702")
		if not param:
			param = ""

		import queue
		waiting = queue.Queue()
		waiting.put('safe')
		waiting.put(param)
		waiting.get()
		bar = waiting.get()

		import xml.etree.ElementTree

		try:
			root = xml.etree.ElementTree.fromstring(bar)

			out = ''.join(root.itertext())

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except Exception:
			RESPONSE += (
				'There was an error reading your XML doc.'
			)

		return RESPONSE

