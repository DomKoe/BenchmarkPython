"""Temporary: every new sink against every flow and source. Not committed."""
import json, shutil, pytest
from conftest import ROOT
from generator.build import check_handler, check_pairing, load_categories
from generator.model import Case, label, load_components
from verify import probe
from verify.listeners import Listeners, loopback_only

def test_sweep(monkeypatch, tmp_path):
    for name in ('testfiles', 'helpers/resources'):
        shutil.copytree(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path); monkeypatch.setattr(probe, 'REPO', tmp_path)
    import hashlib
    real = hashlib.pbkdf2_hmac
    monkeypatch.setattr(hashlib, 'pbkdf2_hmac', lambda name, data, salt, rounds: real(name, data, salt, 1))
    names = (ROOT / 'tests' / '_sweep.txt').read_text().split()
    library, categories = load_components(), load_categories()
    out = []
    with Listeners() as l, loopback_only(), probe.probing(l):
        for sink in names:
            category = library.get('sinks', sink).meta['category']
            for source in library.names('sources'):
                if source.startswith('fastapi_'): continue
                for flow in library.names('flows'):
                    if flow.endswith('_value'): continue
                    case = Case(number=90000, group=f'{category}-00', source=source, flow=flow,
                                sink=sink, page='json_post', default='x',
                                params={'sink0': '1000', 'flow0': '12345'})
                    try:
                        check_pairing(case, library)
                        check_handler(case, library, category, 'exploitability')
                        app = probe.handler_app(case, library)
                        outcome, detail = probe.verify(app, case, library, categories, 'exploitability')
                    except Exception as error:
                        continue
                    out.append([sink, source, flow, label(case, library, 'exploitability'), outcome, detail])
    print('SWEEP' + json.dumps(out))
