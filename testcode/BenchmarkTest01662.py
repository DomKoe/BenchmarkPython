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


async def _BenchmarkTest01662_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01662_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01662_echo(value), _BenchmarkTest01662_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/xxe-00/BenchmarkTest01662', methods=['GET'])
	def BenchmarkTest01662_get():
		return BenchmarkTest01662_post()

	@app.route('/benchmark/xxe-00/BenchmarkTest01662', methods=['POST'])
	def BenchmarkTest01662_post():
		RESPONSE = ""

		import urllib.parse
		
		query_string = request.query_string.decode('utf-8')
		paramLoc = query_string.find("BenchmarkTest01662" + '=')
		if paramLoc == -1:
			return f"request.query_string did not contain expected parameter \'{"BenchmarkTest01662"}\'."
		param = query_string[paramLoc + len("BenchmarkTest01662") + 1:]
		ampLoc = param.find('&')
		if ampLoc != -1:
			param = param[:ampLoc]
		
		param = urllib.parse.unquote_plus(param)

		bar = asyncio.run(_BenchmarkTest01662_collect(param))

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

