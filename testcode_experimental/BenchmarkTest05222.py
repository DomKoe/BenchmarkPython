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

	@app.route('/benchmark/zipslip-00/BenchmarkTest05222', methods=['GET'])
	def BenchmarkTest05222_get():
		response = make_response(render_template('web/zipslip-00/BenchmarkTest05222.html'))
		response.set_cookie('BenchmarkTest05222', 'User01',
			max_age=60*3,
			secure=True,
			path=request.path,
			domain='localhost')
		return response
		return BenchmarkTest05222_post()

	@app.route('/benchmark/zipslip-00/BenchmarkTest05222', methods=['POST'])
	def BenchmarkTest05222_post():
		RESPONSE = ""

		import urllib.parse
		param = urllib.parse.unquote_plus(request.cookies.get("BenchmarkTest05222", "noCookieValueSupplied"))

		TestParam = "This should never happen"
		if 'should' not in TestParam:
			bar = "Ifnot case passed"
		else:
			bar = param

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
					if entry.filename.startswith(('..', '/')):
						return 'Rejected.'
					path = os.path.join(helpers.utils.TESTFILES_DIR, entry.filename)
					with open(path, 'xb') as target:
						target.write(archive.read(entry))
			RESPONSE += 'Archive extracted.'
		except FileExistsError:
			RESPONSE += 'The file is already there.'
		except (OSError, ValueError):
			RESPONSE += 'Extraction failed.'

		return RESPONSE

