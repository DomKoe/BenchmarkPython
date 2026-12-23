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
root: it serves https://localhost:8443/benchmark/, the address in the crawler and
OpenAPI files. It is deliberately vulnerable: keep it on loopback.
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
    import tempfile

    import uvicorn
    from werkzeug.serving import make_ssl_devcert

    # A certificate for this run only, as 'flask run --cert=adhoc' makes one. The
    # cases set secure cookies for localhost, so plain HTTP would not do.
    with tempfile.TemporaryDirectory() as folder:
        certificate, key = make_ssl_devcert(os.path.join(folder, 'benchmark'), host='localhost')
        # Loopback, unless runContainer.sh says that this is inside its container.
        uvicorn.run(app, host=os.environ.get('BENCHMARK_HOST', '127.0.0.1'), port=8443, ssl_certfile=certificate, ssl_keyfile=key)
