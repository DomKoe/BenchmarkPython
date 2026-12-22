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

The FastAPI suite's application, apart from app.py. Run it from the repository
root. It is deliberately vulnerable: keep it on loopback.
'''
import importlib
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse

ROOT = Path(__file__).resolve().parent
TEMPLATES = ROOT / 'templates'

app = FastAPI(openapi_url=None)

for name in sorted(os.listdir(ROOT / 'testcode_fastapi')):
    if name.startswith('Benchmark') and name.endswith('.py'):
        importlib.import_module(f'testcode_fastapi.{name[:-len(".py")]}').init(app)


# After the cases, so that their routes come first.
@app.get('/benchmark/{name:path}')
def show_file(name: str):
    page = name.endswith('.html') and not name.endswith('404.html')
    base = TEMPLATES / 'web' if page else TEMPLATES
    target = (base / name).resolve()
    if not target.is_relative_to(base) or not target.is_file():
        raise HTTPException(404)
    return FileResponse(target)


@app.get('/', response_class=HTMLResponse)
def default_page():
    return ''.join(f'<p><a href="/benchmark/{index.name}">{index.stem}</a></p>'
                   for index in sorted((TEMPLATES / 'web').glob('fastapi-*-Index.html')))


@app.get('/redirected', response_class=HTMLResponse)
def redirected():
    return 'you\'ve been pwned'


if __name__ == '__main__':
    # An ASGI server is not among the requirements; install one to serve the app.
    import uvicorn

    uvicorn.run(app, host='127.0.0.1', port=8000)
