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

from typing import Any

from fastapi import Body, Cookie, File, Form, Header, Path, Query, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from helpers.utils import escape_for_html

def init(app):

	@app.api_route('/benchmark/xxe-00/BenchmarkTest10201', methods=['GET', 'POST'],
		response_class=HTMLResponse)
	def BenchmarkTest10201_post(request: Request):
		RESPONSE = ""

		param = request.query_params.get("BenchmarkTest10201", "")

		map10201 = {}
		map10201['keyA-10201'] = 'a-Value'
		map10201['keyB-10201'] = param
		map10201['keyC'] = 'another-Value'
		bar = map10201['keyB-10201']

		from lxml import etree

		try:
			parser = etree.XMLParser(resolve_entities=False, no_network=True, load_dtd=False)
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
