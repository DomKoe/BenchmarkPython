"""Proof that the labels of sinks added after the first set mean something.

A safe sink: with its guard taken out, one of its own attacks works.
An unsafe sink: its own payload works where the obvious one does not.
"""
import shutil

import pytest

from conftest import ROOT
from generator.build import load_categories
from generator.model import Case, Component, load_components
from verify import probe
from verify.listeners import Listeners, loopback_only

# The sinks that existed before this table; every later one must be in it.
EARLIER = set((ROOT / 'tests' / 'sinks_before_2026_12_23.txt').read_text().split())

# safe sink: (the text of its guard, what stands there without the guard)
SAFE = {
    'cmdi_argv_no_shell': ("['echo', str({@ value @})], ",
                           "f'echo {{@ value @}}', shell=True, "),
    'codeinj_ast_literal_eval': ('ast.literal_eval(', 'eval('),
    'sqli_in_placeholders': (
        'cur.execute(sql, values)',
        "cur.execute('SELECT username from USERS where password = ' + repr('')[0]"
        " + str({@ value @}) + repr('')[0])"),
    'deser_pickle_no_globals': ('def find_class', 'def unused'),
    'hash_pbkdf2_sha256': ("hashlib.pbkdf2_hmac('sha256', ", "hashlib.pbkdf2_hmac('sha1', "),
    'ldapi_hex_every_byte': (
        "''.join(f'\\\\{byte:02x}' for byte in str({@ value @}).encode('utf-8'))",
        'str({@ value @})'),
    'path_basename': ('os.path.basename(str({@ value @}))', 'str({@ value @})'),
    'redirect_fixed_prefix': ("'/benchmark/' + urllib.parse.quote(str({@ value @}))",
                              'str({@ value @})'),
    'cookie_simplecookie_secure': ("jar[cookie]['secure'] = True", 'pass'),
    'rand_uuid4': ('uuid.uuid4().hex', "str(__import__('random').random())"),
    'trust_allowlisted_value': ("if chosen in ('light', 'dark'):", 'if True:'),
    'xpath_lxml_int_cast': ('int(str({@ value @}))', 'str({@ value @})'),
    'xxe_doctype_refused': ("'<!DOCTYPE' in text", 'False'),
    'xss_autoescaped_template': ('{{ value }}', '{{ value|safe }}'),
    'ssrf_header_value': ("urllib.request.Request(helpers.outbound.SERVICE + '/status',",
                          'urllib.request.Request(str({@ value @}),'),
    'ssti_format_escaped': ("'<p>Hello {}</p>'.format(markupsafe.escape(str({@ value @})))",
                            "__import__('flask').render_template_string(str({@ value @}))"),
    'nosqli_in_string_list': ("{'$in': [str({@ value @})]}", '{@ value @}'),
    'log_repr': ("'Search: %r'", "'Search: %s'"),
    'log_breaks_replaced': (r"re.sub(r'[\r\n]', ' ', str({@ value @}))", 'str({@ value @})'),
    'log_unicode_escape': ("str({@ value @}).encode('unicode_escape').decode('ascii')",
                           'str({@ value @})'),
    'log_json_encoded': ('json.dumps({@ value @}, default=str)', 'str({@ value @})'),
    'csv_apostrophe_prefix': ('entry = "\'" + entry', 'pass'),
    'csv_always_prefixed': ('"\'" + str({@ value @})', 'str({@ value @})'),
    'csv_labelled_cell': ("'Search: ' + str({@ value @})", 'str({@ value @})'),
    'csv_alphanumeric_only': ('if not entry.isalnum():', 'if False:'),
    'zip_entry_extract': ('archive.extract(entry, helpers.utils.TESTFILES_DIR)',
                          "open(os.path.join(helpers.utils.TESTFILES_DIR, entry.filename), 'xb').close()"),
    'zip_entry_realpath_check': ('if not path.startswith(root + os.sep):', 'if False:'),
    'zip_entry_basename': ('os.path.basename(entry.filename)', 'entry.filename'),
    'zip_entry_dotdot_refused': ("if entry.filename.startswith('/') or '..' in entry.filename.split('/'):",
                                 'if False:'),
}
# unsafe sink: a value that a reader might try first, and that it stops
UNSAFE = {
    'cmdi_semicolon_denylist': 'x; echo PROBE$((40+2))',
    'codeinj_eval_no_builtins': "str(6*7) and 'PROBE' + str(6*7)",
    'sqli_backslash_quotes': "' OR '1'='1",
    # os.getenv, refused by its module
    'deser_pickle_module_denylist': '@os-pickle',
    'hash_algorithm_table': None,               # the sink alone decides: any value
    'ldapi_escape_parentheses': 'zzz)(uid=foo',
    'path_dotdot_removed_once': '../helpers/resources/xxe.txt',
    'redirect_prefix_check': 'https://evil.example/',
    'cookie_secure_omitted': None,
    'rand_random_choices': None,
    'trust_session_update': None,
    'xpath_lxml_double_quotes_removed': '" or true() or "',
    'xxe_system_keyword_refused': ('<!DOCTYPE t [<!ENTITY x SYSTEM '
                                   '"file://@root/helpers/resources/xxe.txt">]><t>&x;</t>'),
    'xss_unquoted_attribute': '<script>PROBE</script>',
    'ssrf_host_only_check': 'http://localhost:@tport/',
    'ssti_expression_marker_check': 'PROBE{{6*7}}',
    'nosqli_regex_prefix': {'$ne': None},       # an object, read as text
    'log_concat': None,                         # any line break does it
    'log_percent_argument': None,
    'log_line_feed_removed': 'x\nPROBE-entry',
    'log_crlf_pair_removed': 'x\r\nPROBE-entry',
    'csv_writer_plain': None,
    'csv_quote_all': None,
    'csv_equals_prefixed': '=PROBE+1',
    'csv_equals_stripped': '=PROBE+1',
    'zip_entry_join': None,
    'zip_entry_prefix_check': '@root/probe-{case}',
    'zip_entry_dotdot_removed_once': '../probe-{case}',
    'zip_entry_leading_dotdot_check': '../probe-{case}',
}

# sinks whose attacks need an object, which a form cannot send
FROM_JSON = {'nosqli_in_string_list', 'nosqli_regex_prefix'}


def test_every_later_sink_is_proved_here():
    assert set(load_components().names('sinks')) - EARLIER == set(SAFE) | set(UNSAFE)


@pytest.fixture(autouse=True)
def isolated(monkeypatch, tmp_path):
    for name in ('testfiles', 'helpers/resources'):
        shutil.copytree(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(probe, 'REPO', tmp_path)
    with Listeners() as listeners, loopback_only(), probe.probing(listeners):
        yield


def prepared(sink, library):
    """(sink settings, probe, payload, a function that sends the sink one value)."""
    category = load_components().get('sinks', sink).meta['category']
    case = Case(number=90000, group=f'{category}-00',
                source='json_body_param' if sink in FROM_JSON else 'form', flow='assign',
                sink=sink, page='json_post', params={'sink0': '1000'})
    meta, source, check, payload = probe.prepare(case, library, load_categories(),
                                                 'exploitability')
    app = probe.handler_app(case, library)

    def send(value):
        value = probe.delivered(source, probe.substituted(value, case))
        hit, status, _ = probe.observe(app, case, source, value, check, check['check'])
        return hit, status

    return meta, check, payload, send


def without_guard(sink):
    old, new = SAFE[sink]
    real = load_components()
    found = real.get('sinks', sink)
    assert found.body.count(old) == 1

    class Twin:
        def get(self, kind, name):
            if (kind, name) != ('sinks', sink):
                return real.get(kind, name)
            return Component(kind, name, found.meta, found.body.replace(old, new))

    return Twin()


@pytest.mark.parametrize('sink', SAFE)
def test_a_safe_sink_holds_against_every_attack(sink):
    meta, check, payload, send = prepared(sink, load_components())
    assert meta['safety'] == 'safe'
    hit, status = send(check['benign'])
    assert hit is False and status < 400
    for attack in [payload, *meta.get('attacks', [])]:
        assert send(attack)[0] is False, attack


@pytest.mark.parametrize('sink', SAFE)
def test_without_its_guard_one_of_the_attacks_works(sink):
    meta, check, payload, send = prepared(sink, without_guard(sink))
    assert any(send(attack)[0] for attack in [payload, *meta.get('attacks', [])])


@pytest.mark.parametrize('sink', UNSAFE)
def test_an_unsafe_sink_yields_to_its_payload_and_not_to_the_obvious_one(sink):
    meta, check, payload, send = prepared(sink, load_components())
    assert meta['safety'] == 'unsafe'
    assert send(payload)[0] is True
    obvious = UNSAFE[sink]
    if obvious is None:                         # every value does it: nothing to refuse
        return
    if obvious == '@os-pickle':
        obvious = OS_PICKLE
    assert send(obvious)[0] is False


# base64 of pickle.dumps of a call to os.getenv('PROBE_UNSET', 'PROBE42')
OS_PICKLE = __import__('base64').urlsafe_b64encode(
    b'cos\ngetenv\n(VPROBE_UNSET\nVPROBE42\ntR.').decode()


def test_the_autoescaped_template_shows_the_value():
    case = Case(number=90000, group='xss-00', source='form', flow='assign',
                sink='xss_autoescaped_template', page='json_post')
    app = probe.handler_app(case, load_components())
    response = app.test_client().post(f'/benchmark/{case.group}/{case.name}',
                                      data={case.name: '<b>hi'})
    assert 'Parameter value: &lt;b&gt;hi' in response.get_data(as_text=True)
