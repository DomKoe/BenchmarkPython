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


async def _BenchmarkTest01608_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest01608_collect(value):
	answers = await asyncio.gather(_BenchmarkTest01608_echo(value), _BenchmarkTest01608_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01608', methods=['GET'])
	def BenchmarkTest01608_get():
		return BenchmarkTest01608_post()

	@app.route('/benchmark/pathtraver-00/BenchmarkTest01608', methods=['POST'])
	def BenchmarkTest01608_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest01608")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest01608_collect(param))

		import os
		import helpers.utils

		fileName = None
		fd = None

		try:
			fileName = f'{helpers.utils.TESTFILES_DIR}/{os.path.basename(str(bar))}'
			fd = open(fileName, 'rb')
			RESPONSE += (
				f'The beginning of file: \'{escape_for_html(fileName)}\' is:\n\n'
				f'{escape_for_html(fd.read(1000).decode('utf-8'))}'
			)
		except (IOError, ValueError) as e:
			RESPONSE += (
				f'Problem reading from file \'{escape_for_html(fileName)}\': '
				f'{escape_for_html(str(e))}'
			)
		finally:
			try:
				if fd is not None:
					fd.close()
			except IOError:
				pass # "// we tried..."

		return RESPONSE

