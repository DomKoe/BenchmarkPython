"""Every category has a page, and the links in the user documentation resolve."""
import re
from pathlib import Path

import pytest

from generator.categories import load_categories

ROOT = Path(__file__).resolve().parent.parent
PAGES = ROOT / 'docs' / 'categories'
DOCUMENTS = [ROOT / 'README.md', ROOT / 'docs' / 'CONTRIBUTING.md', *sorted(PAGES.glob('*.md'))]
LINK = re.compile(r'\]\(\s*([^)\s]+)')


def test_every_category_has_a_page():
    assert {page.stem for page in PAGES.glob('*.md')} == set(load_categories())


def test_readme_links_every_page():
    readme = (ROOT / 'README.md').read_text(encoding='utf-8')
    for name in load_categories():
        assert f'](docs/categories/{name}.md)' in readme


@pytest.mark.parametrize('document', DOCUMENTS, ids=lambda path: str(path.relative_to(ROOT)))
def test_relative_links_resolve(document):
    links = [link for link in LINK.findall(document.read_text(encoding='utf-8'))
             if not link.startswith(('http:', 'https:', 'mailto:', '#'))]
    missing = [link for link in links
               if not (document.parent / link.split('#')[0]).exists()]
    assert not missing


def test_links_are_found():
    assert LINK.findall((ROOT / 'README.md').read_text(encoding='utf-8'))


@pytest.mark.parametrize('results', ['expectedresults-0.4.csv',
                                     'expectedresults-experimental-0.1.csv',
                                     'expectedresults-fastapi-0.1.csv'])
def test_the_readme_table_counts_the_cases(results):
    labels = [line.split(',')[2] == 'true'
              for line in (ROOT / results).read_text(encoding='utf-8').splitlines()
              if line.startswith('BenchmarkTest')]
    cell = f'{len(labels):,} ({sum(labels):,} / {len(labels) - sum(labels):,})'
    row = next(line for line in (ROOT / 'README.md').read_text(encoding='utf-8').splitlines()
               if line.endswith(f'| `{results}` |'))
    assert f'| {cell} |' in row


def test_the_readme_repeats_the_verification_results():
    report = (ROOT / 'docs' / 'verification-results.md').read_text(encoding='utf-8')
    main, experimental, fastapi = re.findall(r'\| Confirmed \| ([\d,]+) \|', report)
    unverifiable = re.search(r'\| Not verifiable \| ([\d,]+) \|', report).group(1)
    assert (f'main suite {main} confirmed and {unverifiable} not verifiable, experimental '
            f'{experimental} confirmed, FastAPI {fastapi} confirmed') in \
        (ROOT / 'README.md').read_text(encoding='utf-8')
