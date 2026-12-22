import re

from conftest import ROOT, expected_results

CRAWLER = ROOT / 'data' / 'benchmark-crawler-http.xml'
# RFC 9110 token characters, the only ones an HTTP header name may contain.
TOKEN = re.compile(r"^[!#$%&'*+.^_`|~0-9A-Za-z-]+$")


def test_crawler_header_names_are_valid_http_tokens():
    names = re.findall(r'<header name="([^"]*)"', CRAWLER.read_text())
    assert [n for n in names if not TOKEN.match(n)] == []


def test_handlers_use_no_undefined_names():
    import subprocess
    import sys
    result = subprocess.run(
        [sys.executable, '-m', 'pyflakes', str(ROOT / 'testcode')],
        capture_output=True, text=True)
    assert [line for line in result.stdout.splitlines() if 'undefined name' in line] == []
