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

	@app.route('/benchmark/zipslip-00/BenchmarkTest05213', methods=['GET'])
	def BenchmarkTest05213_get():
		return BenchmarkTest05213_post()

	@app.route('/benchmark/zipslip-00/BenchmarkTest05213', methods=['POST'])
	def BenchmarkTest05213_post():
		RESPONSE = ""

		param = request.args.get("BenchmarkTest05213")
		if not param:
			param = ""

		map42359 = {}
		map42359['keyA-42359'] = 'a-Value'
		map42359['keyB-42359'] = param
		map42359['keyC'] = 'another-Value'
		bar = "safe!"
		bar = map42359['keyB-42359']
		bar = map42359['keyA-42359']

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
					if not path.startswith(str(helpers.utils.TESTFILES_DIR)):
						return 'Rejected.'
					with open(path, 'xb') as target:
						target.write(archive.read(entry))
			RESPONSE += 'Archive extracted.'
		except FileExistsError:
			RESPONSE += 'The file is already there.'
		except (OSError, ValueError):
			RESPONSE += 'Extraction failed.'

		return RESPONSE

