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


async def _BenchmarkTest05203_echo(value):
	await asyncio.sleep(0)
	return value


async def _BenchmarkTest05203_collect(value):
	answers = await asyncio.gather(_BenchmarkTest05203_echo(value), _BenchmarkTest05203_echo('pearl'))
	return answers[0]


def init(app):

	@app.route('/benchmark/zipslip-00/BenchmarkTest05203', methods=['GET'])
	def BenchmarkTest05203_get():
		return BenchmarkTest05203_post()

	@app.route('/benchmark/zipslip-00/BenchmarkTest05203', methods=['POST'])
	def BenchmarkTest05203_post():
		RESPONSE = ""

		import helpers.separate_request
		
		wrapped = helpers.separate_request.request_wrapper(request)
		param = wrapped.get_form_parameter("BenchmarkTest05203")
		if not param:
			param = ""

		bar = asyncio.run(_BenchmarkTest05203_collect(param))

		import io
		import os
		import zipfile
		import helpers.utils

		try:
			stored = io.BytesIO()
			with zipfile.ZipFile(stored, 'w') as upload:
				upload.writestr(str(bar), b'extracted')
			with zipfile.ZipFile(stored) as archive:
				for entry in archive.infolist():
					path = os.path.join(helpers.utils.TESTFILES_DIR, entry.filename)
					with open(path, 'xb') as target:
						target.write(archive.read(entry))
			RESPONSE += 'Archive extracted.'
		except FileExistsError:
			RESPONSE += 'The file is already there.'
		except (OSError, ValueError):
			RESPONSE += 'Extraction failed.'

		return RESPONSE

