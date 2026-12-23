"""A wrong label would be noticed: in every category of every suite, both ways round."""
import functools
import shutil
import urllib.request

import pytest

from conftest import ROOT
from generator.build import load_categories, manifest_path
from generator.generate import SUITES
from generator.model import label, load_components, load_manifest, safe_only_by_cross_site
from verify import probe
from verify.listeners import Listeners, loopback_only


@functools.cache
def suite(name):
    release, cases = load_manifest(manifest_path(name))
    return release.get('labelling', 'pattern'), cases


@functools.cache
def components():
    return load_components()


def category(case):
    return components().get('sinks', case.sink).meta['category']


def pairs():
    return [(name, found, vulnerable)
            for name in SUITES
            for found in sorted({category(case) for case in suite(name)[1]})
            for vulnerable in (True, False)]


@pytest.fixture
def isolated(monkeypatch, tmp_path):
    """A workspace apart from the repository, listeners for SSRF, and no way off loopback."""
    for name in ('http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy'):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(urllib.request, '_opener', None)
    for name in ('testfiles', 'helpers/resources'):
        shutil.copytree(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(probe, 'REPO', tmp_path)
    with Listeners() as listeners, loopback_only(), probe.probing(listeners):
        yield


@pytest.mark.parametrize('name, wanted, vulnerable', pairs())
def test_a_flipped_label_is_contradicted(isolated, monkeypatch, name, wanted, vulnerable):
    rule, cases = suite(name)
    library, categories = components(), load_categories()
    candidates = [case for case in cases
                  if category(case) == wanted and label(case, library, rule) is vulnerable
                  and not safe_only_by_cross_site(case, library, rule)]
    if not candidates:
        pytest.skip(f'the suite has no such case in {wanted}')
    for case in candidates:
        app = probe.handler_app(case, library)
        if probe.verify(app, case, library, categories, rule)[0] == 'confirmed':
            break
    else:
        pytest.fail('no case of this category and label is confirmed')

    monkeypatch.setattr(probe, 'label', lambda *args: not vulnerable)
    outcome, detail = probe.verify(probe.handler_app(case, library), case, library,
                                   categories, rule)

    assert outcome == 'contradicted', (case.name, case.sink, detail)
