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

import asyncio


async def _BenchmarkTest01453_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01453_second(value):
	results = await asyncio.gather(_BenchmarkTest01453_echo(value), _BenchmarkTest01453_echo('second_result'))
	return results[1]


def init(app):

	@app.route('/benchmark/xxe-00/BenchmarkTest01453', methods=['GET'])
	def BenchmarkTest01453_get():
		return BenchmarkTest01453_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01453', methods=['POST'])
	def BenchmarkTest01453_post():
		RESPONSE = ""

		values = request.form.getlist("BenchmarkTest01453")
		param = ""
		if values:
			param = values[0]

		bar = asyncio.run(_BenchmarkTest01453_second(param))

		import xml.dom.minidom
		import xml.sax.handler

		try:
			parser = xml.sax.make_parser()
			# all features are disabled by default
			parser.setFeature(xml.sax.handler.feature_external_ges, True)

			doc = xml.dom.minidom.parseString(bar, parser)

			out = ''
			processing = [doc.documentElement]
			while processing:
				e = processing.pop(0)
				if e.nodeType == xml.dom.Node.TEXT_NODE:
					out += e.data
				else:
					processing[:0] = e.childNodes

			RESPONSE += (
				f'Your XML doc results are: <br>{escape_for_html(out)}'
			)
		except:
			RESPONSE += (
				f'There was an error reading your XML doc:<br>{escape_for_html(bar)}'
			)

		return RESPONSE

