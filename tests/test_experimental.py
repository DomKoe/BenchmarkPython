"""The experimental suite: ssrf, ssti and nosqli, apart from the main suite."""
import collections
import functools
import subprocess
import sys
import urllib.request
from xml.dom import minidom

import pytest

from conftest import ROOT, expected_results
from generator.build import build, layout, load_categories, manifest_path, results_name
from generator.generate import SUITES, differences, main, write
from generator.model import Component, label, load_components, load_manifest
from generator.render import render_text
from verify import probe
from verify.listeners import Listeners, loopback_only

NEW = {'ssrf': 918, 'ssti': 1336, 'nosqli': 943, 'loginjection': 117, 'csvi': 1236, 'zipslip': 22}
# Every id the BenchmarkUtils scorer knows that the main suite may use.
SCORER = {'cmdi', 'codeinj', 'deserialization', 'hash', 'ldapi', 'pathtraver', 'redirect',
          'securecookie', 'sqli', 'trustbound', 'weakrand', 'xpathi', 'xss', 'xxe'}


@functools.cache
def suite():
    release, cases = load_manifest(manifest_path('experimental'))
    return release, cases, load_components()


def labelled(case):
    release, _, library = suite()
    return label(case, library, release['labelling'])


def category(case):
    return suite()[2].get('sinks', case.sink).meta['category']


def test_names_of_the_new_suite_cannot_meet_the_main_ones():
    release = suite()[0]
    names = layout(release)
    assert release['labelling'] == 'exploitability'
    assert names == {'testcode': 'testcode_experimental',
                     'crawler': 'data/benchmark-crawler-experimental.xml',
                     'openapi': 'data/openapi-experimental.yaml',
                     'metadata': 'data/case-metadata-experimental.csv',
                     'results': 'expectedresults-experimental-0.1.csv'}
    assert results_name(release) != results_name({'version': release['version']})
    files = build(manifest_path('experimental'))
    main_files = build(manifest_path('extended'))
    shared = set(files) & set(main_files)
    assert all(path.startswith('helpers/generated/') for path in shared), shared


def test_each_new_category_has_enough_cases_of_both_labels():
    _, cases, library = suite()
    assert min(case.number for case in cases) == 5001
    count = collections.Counter((category(case), labelled(case)) for case in cases)
    for name, cwe in NEW.items():
        assert load_categories()[name]['cwe'] == cwe
        assert count[name, True] >= 5 and count[name, False] >= 5
        assert count[name, True] + count[name, False] >= 20
    for sink in {case.sink for case in cases}:
        labels = {labelled(case) for case in cases if case.sink == sink}
        unsafe = library.get('sinks', sink).meta['safety'] == 'unsafe'
        assert labels == ({True, False} if unsafe else {False}), sink


def test_main_results_use_only_scorer_categories():
    assert {category for category, _, _ in expected_results().values()} <= SCORER
    assert not SCORER & set(NEW)


def test_neither_suite_calls_the_other_stale(tmp_path):
    files = {'testcode/BenchmarkTest00001.py': '', 'templates/web/a-00/BenchmarkTest00001.html': '',
             'testcode_experimental/BenchmarkTest05001.py': '',
             'templates/web/b-00/BenchmarkTest05001.html': ''}
    write(files, tmp_path, owned=SUITES['extended'] + SUITES['experimental'])
    for name in SUITES:
        mine = {path: '' for path in files
                if ('05001' in path) == (name == 'experimental')}
        assert differences(mine, tmp_path, owned=SUITES[name]) == ([], [])
    assert differences({}, tmp_path, owned=SUITES['experimental'])[1] == [
        'templates/web/b-00/BenchmarkTest05001.html',
        'testcode_experimental/BenchmarkTest05001.py']


def test_check_covers_every_suite(capsys):
    assert main(['--check']) == 0
    stray = ROOT / 'testcode_experimental' / 'BenchmarkTest09999.py'
    stray.write_text('')
    try:
        assert main(['--check']) == 1
    finally:
        stray.unlink()


def test_a_sink_that_needs_a_structure_is_fed_by_sources_that_say_so():
    _, cases, library = suite()
    for case in cases:
        sink = library.get('sinks', case.sink).meta
        source = library.get('sources', case.source).meta
        if 'structure' in sink.get('needs', []) and source['controllable']:
            carries = source['send'] == 'json'
            assert ('structure' in source.get('cannot_carry', [])) != carries, case.name


def test_objects_reach_structure_sinks_only_through_flows_that_pass_them_on():
    _, cases, library = suite()
    for case in cases:
        if not (labelled(case) and case.source.startswith('json_body')
                and 'structure' in library.get('sinks', case.sink).meta.get('needs', [])):
            continue
        assert passes_objects_on(case), case.name


@pytest.fixture
def loopback(monkeypatch, tmp_path):
    """Listeners for SSRF, and no way off this machine while handlers run."""
    for name in ('http_proxy', 'https_proxy', 'HTTP_PROXY', 'HTTPS_PROXY', 'all_proxy'):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(urllib.request, '_opener', None)
    (tmp_path / 'testfiles').mkdir()
    monkeypatch.chdir(tmp_path)                 # the sinks name their files relatively
    monkeypatch.setattr(probe, 'REPO', tmp_path)
    with Listeners() as listeners, loopback_only(), probe.probing(listeners):
        yield listeners


def test_every_case_gets_the_outcome_its_label_says(loopback):
    """Safe cases are also sent every attack; see verify/probe.py."""
    release, cases, library = suite()
    categories = load_categories()
    wrong = {}
    for case in cases:
        outcome, detail = probe.verify(probe.handler_app(case, library), case, library,
                                       categories, release['labelling'])
        if outcome != 'confirmed':
            wrong[case.name] = (case.sink, case.source, case.flow, outcome, detail)
    assert wrong == {}


def test_an_attack_that_works_contradicts_a_safe_label(loopback):
    release, cases, library = suite()
    case = next(c for c in cases if c.sink == 'ssti_context_value')
    categories = load_categories()
    categories['ssti'] = {**categories['ssti'], 'attacks': ['SafeText-PROBE42']}

    outcome, detail = probe.verify(probe.handler_app(case, library), case, library,
                                   categories, release['labelling'])

    assert outcome == 'contradicted' and 'SafeText-PROBE42' in detail


@pytest.mark.parametrize('address', ['198.51.100.7', 'example.invalid'])
def test_the_guard_refuses_to_leave_loopback(address):
    import socket
    with loopback_only(), pytest.raises(OSError):
        socket.create_connection((address, 80), timeout=1)


@pytest.mark.parametrize('body, only', [
    ('\t\turllib.request.urlopen({@ value @})\n', True),
    ("\t\tconn.request('GET', {@ value @})\n", True),
    ('\t\turllib.request.urlopen(request.args[{@ value @}])\n', False),
    ('\t\tflask.request.args; {@ value @}\n', False),
    ('\t\tconn.request(param, {@ value @})\n', False),
])
def test_the_standard_library_is_not_taken_for_client_data(body, only):
    assert probe.reads_only_its_value(body) is only


def test_crawler_and_api_description_list_every_case():
    _, cases, _ = suite()
    files = build(manifest_path('experimental'))
    tests = minidom.parseString(files['data/benchmark-crawler-experimental.xml'])
    assert ([t.getAttribute('tcName') for t in tests.getElementsByTagName('benchmarkTest')]
            == [case.name for case in sorted(cases, key=lambda c: c.number)])
    assert all(f'/{case.group}/{case.name}:' in files['data/openapi-experimental.yaml']
               for case in cases)


def test_the_app_serves_both_suites_and_starts_without_mongomock():
    code = ('import sys; sys.modules["mongomock"] = None\n'
            'from app import app\n'
            'rules = {r.rule.rsplit("/", 1)[-1] for r in app.url_map.iter_rules()}\n'
            'assert "BenchmarkTest00001" in rules and "BenchmarkTest05001" in rules\n')
    subprocess.run([sys.executable, '-c', code], cwd=ROOT, check=True)


def test_handlers_use_no_undefined_names():
    result = subprocess.run(
        [sys.executable, '-m', 'pyflakes', str(ROOT / 'testcode_experimental')],
        capture_output=True, text=True)
    assert [line for line in result.stdout.splitlines() if 'undefined name' in line] == []


def passes_objects_on(case):
    """Does the case's flow hand an object to its sink unchanged?"""
    library = suite()[2]
    flow = library.get('flows', case.flow).meta
    value = {'$ne': None}
    context = {'test': case.name, **case.params}
    names = {'param': value, 'bar': value}
    helper = flow.get('helper')
    if helper and not library.get('helpers', helper).meta.get('module'):
        exec(render_text(library.get('helpers', helper).body, context), names)
    body = render_text(library.get('flows', case.flow).body, context)
    try:
        exec('if True:\n' + body if body.strip() else '', names)
    except (TypeError, ValueError, AttributeError):
        return False
    return names['param' if flow.get('direct') else 'bar'] is value


def test_every_safe_sink_is_sent_non_string_json_values():
    """Only a JSON source can deliver one, and only through such a flow."""
    _, cases, library = suite()
    safe = {case.sink for case in cases
            if library.get('sinks', case.sink).meta['safety'] == 'safe'}
    reached = {case.sink for case in cases
               if case.source.startswith('json_body') and passes_objects_on(case)}
    assert safe - reached == set()


def test_reading_a_local_file_counts_for_an_outbound_probe(loopback):
    case = next(c for c in suite()[1] if c.sink == 'ssrf_urlopen' and labelled(c))
    (probe.REPO / 'helpers' / 'resources').mkdir(parents=True)
    (probe.REPO / 'helpers' / 'resources' / 'xxe.txt').write_text('XXE Attack SUCCESSFUL')
    library = suite()[2]
    source = library.get('sources', case.source).meta

    hit, _, _ = probe.observe(probe.handler_app(case, library), case, source,
                              probe.filled('file://@root/helpers/resources/xxe.txt'),
                              {}, 'listener')

    assert hit


def test_every_source_that_only_delivers_strings_says_so():
    library = load_components()
    for name in library.names('sources'):
        source = library.get('sources', name).meta
        assert ('structure' in source.get('cannot_carry', [])) != (source['send'] == 'json'), name


@pytest.mark.parametrize('path, hit', [
    ('/lookup?q=status', False),
    ('/lookup?q=status%26next%3Dx', False),
    ('/lookup?q=', False),
    ('/status', False),
    ('/lookup?q=status&next=x', True),
    ('/lookup?q=a&q=b', True),
    ('/lookup?next=x', True),
    ('/lookup', True),
    ('/status?next=x', True),
])
def test_the_backend_notices_parameters_the_application_did_not_mean_to_send(loopback, path, hit):
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    loopback.reset()
    opener.open(f'http://127.0.0.1:{loopback.service_port}{path}', timeout=3).close()
    assert loopback.hit() is hit


def test_an_unencoded_query_value_contradicts_the_safe_label(loopback):
    release, cases, library = suite()
    case = next(c for c in cases if c.sink == 'ssrf_query_value' and c.source == 'form')
    sink = library.get('sinks', case.sink)
    encode = "urllib.parse.quote({@ value @}, safe='')"
    assert encode in sink.body

    class Unencoded:
        def get(self, kind, name):
            if (kind, name) != ('sinks', case.sink):
                return library.get(kind, name)
            return Component(kind, name, sink.meta, sink.body.replace(encode, '{@ value @}'))

    outcome, detail = probe.verify(probe.handler_app(case, Unencoded()), case, Unencoded(),
                                   load_categories(), release['labelling'])

    assert outcome == 'contradicted' and 'next=' in detail


@pytest.mark.parametrize('function', ['gethostbyname', 'gethostbyname_ex'])
def test_the_guard_looks_no_name_up(monkeypatch, function):
    import socket
    asked = []
    monkeypatch.setattr(socket, function, lambda name: asked.append(name) or 'answer')
    with loopback_only():
        with pytest.raises(OSError):
            getattr(socket, function)('example.invalid')
        assert asked == []
        assert getattr(socket, function)('localhost') == 'answer'
    assert asked == ['localhost']


def test_the_guard_covers_connect_ex():
    import socket
    with loopback_only(), socket.socket() as client, pytest.raises(OSError):
        client.settimeout(1)
        client.connect_ex(('198.51.100.7', 80))
