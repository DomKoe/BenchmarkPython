"""The component review (docs/component-review.md) and what it found."""
import asyncio
import re
import shlex
import textwrap

import markupsafe
import pytest

from conftest import ROOT
from generator.build import build
from generator.model import Case, label, load_components
from generator.render import render_text

REVIEW = ROOT / 'docs' / 'component-review.md'
VERDICTS = {'holds', 'holds, with limits', 'corrected', 'not reviewed: excluded'}
LIBRARY = load_components()


def entries(kind):
    """{component: verdict} from the table under the heading for kind."""
    text = REVIEW.read_text(encoding='utf-8')
    section = text.split(f'\n## {kind.title()}\n', 1)[1].split('\n## ', 1)[0]
    rows = re.findall(r'^\| `(\w+)` \|[^|]*\| ([^|]+) \|', section, re.M)
    assert len(rows) == len(dict(rows)), f'{kind}: a component is listed twice'
    return {name: verdict.strip() for name, verdict in rows}


@pytest.mark.parametrize('kind', ['sources', 'flows', 'sinks'])
def test_every_component_has_a_verdict(kind):
    listed = entries(kind)
    assert set(listed) == set(LIBRARY.names(kind))
    assert set(listed.values()) <= VERDICTS


# The header keys the table leaves out: the section or another column says them.
UNSHOWN = ('send', 'framework', 'category')
SHOWN = ('safety', 'decides', 'controllable', 'taint', 'transform', 'handler', 'helper',
         'cannot_carry', 'cross_site', 'encodes_markup', 'needs', 'needs_cross_site', 'neutralised_by',
         'undone_by', 'rejects_all', 'only_categories', 'exploitability')


def shown(value):
    if isinstance(value, dict):
        return '{' + ', '.join(f'{k}: {shown(v)}' for k, v in value.items()
                               if k not in ('probe', 'undone_probe')) + '}'
    if isinstance(value, list):
        return '[' + ', '.join(map(shown, value)) + ']'
    return str(value).lower() if isinstance(value, bool) else str(value)


@pytest.mark.parametrize('kind', ['sources', 'flows', 'sinks'])
def test_the_claims_column_is_what_the_headers_say(kind):
    text = REVIEW.read_text(encoding='utf-8')
    section = text.split(f'\n## {kind.title()}\n', 1)[1].split('\n## ', 1)[0]
    listed = dict(re.findall(r'^\| `(\w+)` \|([^|]*)\|', section, re.M))
    for name in LIBRARY.names(kind):
        meta = LIBRARY.get(kind, name).meta
        claims = ', '.join(f'{key}: {shown(meta[key])}' for key in SHOWN
                           if key in meta and key not in UNSHOWN)
        assert listed[name].strip() == claims, name


def test_quoting_a_markup_value_does_not_quote_it():
    word = shlex.quote(markupsafe.escape('x\n echo y'))
    # The quotes around the word come out as entities, and the line break stays.
    assert str(word) == '&#39;x\n echo y&#39;'
    assert shlex.quote('x\n echo y') == "'x\n echo y'"


def run_flow(name, value):
    """What the flow makes of value, or None if it raises."""
    flow = LIBRARY.get('flows', name)
    context = {'test': 'BenchmarkTest00001', 'flow0': '1'}
    names = {'param': value, 'asyncio': asyncio}
    helper = flow.meta.get('helper')
    if helper and not LIBRARY.get('helpers', helper).meta.get('module'):
        exec(render_text(LIBRARY.get('helpers', helper).body, context), names)
    try:
        exec(textwrap.dedent(render_text(flow.body, context)), names)
    except (TypeError, AttributeError, ValueError):
        return None
    return names['bar']


KEEPING = [name for name in LIBRARY.names('flows')
           if name not in ('direct', 'none') and LIBRARY.get('flows', name).meta['taint'] == 'preserves']


@pytest.mark.parametrize('name', KEEPING)
def test_a_flow_header_says_what_it_cannot_carry(name):
    lost = set(LIBRARY.get('flows', name).meta.get('cannot_carry', []))
    values = (['a', 'b'], {'a': 'b'}, True)
    assert ('structure' in lost) == any(run_flow(name, value) is not value for value in values)
    # The padding is what a flow that shortens the value cuts off.
    padding = LIBRARY.get('flows', name).meta.get('probe_padding', '')
    for prop, text in (('separator', 'a/b'), ('colon', 'a:b'), ('newline', 'a\nb')):
        result = run_flow(name, text + padding)
        assert (prop in lost) == (text not in str(result)), prop


def case(source, flow, sink, category):
    return Case(number=1, group=f'{category}-00', source=source, flow=flow, sink=sink,
                page='json_post', params={'sink0': '1', 'flow0': '1'})


@pytest.mark.parametrize('source, flow, sink, category, vulnerable', [
    # A flow that turns a list into text, or raises on it.
    ('json_body_param', 'superstring_slice', 'xpath_lxml_variables', 'xpathi', False),
    ('json_body_param', 'append_suffix', 'nosqli_find_value', 'nosqli', False),
    ('json_body_param', 'assign', 'nosqli_find_value', 'nosqli', True),
    # Escaping.
    ('form', 'html_escape', 'sqli_string_format', 'sqli', False),
    ('form', 'html_escape', 'sqli_numeric_quotes', 'sqli', True),
    ('form', 'html_escape', 'ssti_flask_concat', 'ssti', True),
    ('form', 'esapi_escape', 'ssti_flask_concat', 'ssti', False),
    ('form', 'esapi_escape', 'path_open_read', 'pathtraver', False),
    ('form', 'esapi_escape', 'cmdi_shell_string', 'cmdi', True),
    ('form', 'markupsafe_escape', 'cmdi_quote_word', 'cmdi', True),
    ('form', 'html_escape', 'cmdi_quote_word', 'cmdi', False),
    # Only a line break gets past the escaped quotes.
    ('header', 'markupsafe_escape', 'cmdi_quote_word', 'cmdi', True),
    ('header_name', 'markupsafe_escape', 'cmdi_quote_word', 'cmdi', False),
    ('fastapi_header', 'markupsafe_escape', 'cmdi_quote_word', 'cmdi', False),
    ('fastapi_path', 'markupsafe_escape', 'cmdi_quote_word', 'cmdi', False),
    ('form', 'append_suffix', 'nosqli_json_value', 'nosqli', False),
    # What a header name cannot carry.
    ('header_name', 'assign', 'ssrf_urlopen', 'ssrf', False),
    ('header_name', 'assign', 'xxe_lxml_resolve_entities', 'xxe', False),
    ('header_name', 'assign', 'ssti_raw_block', 'ssti', False),
    ('header_name', 'assign', 'ssti_brace_strip', 'ssti', False),
    ('header_name', 'assign', 'ssti_flask_concat', 'ssti', True),
    ('header_name', 'assign', 'nosqli_json_value', 'nosqli', False),
    ('header_name', 'assign', 'xpath_lxml_concat', 'xpathi', True),
])
def test_combinations_the_review_corrected(source, flow, sink, category, vulnerable):
    assert label(case(source, flow, sink, category), LIBRARY, 'exploitability') is vulnerable


@pytest.mark.parametrize('source, flow, refused', [
    ('session', 'none', True),
    ('session_param', 'assign', True),
    ('session_discarded_other_key', 'none', True),
    ('session_unwrapped_discarded_stored', 'none', False),
])
def test_a_safe_trust_boundary_case_needs_a_handler_that_stores_nothing(source, flow, refused,
                                                                        tmp_path):
    manifest = tmp_path / 'one.yaml'
    manifest.write_text(
        "release: {version: '9', date: '2026-12-22', labelling: exploitability}\n"
        'cases:\n- {number: 1, group: trustbound-00, source: ' + source + ', flow: ' + flow
        + ', sink: trust_theme_lookup, page: session_header}\n')
    if refused:
        with pytest.raises(ValueError, match='stores client data'):
            build(manifest)
    else:
        build(manifest)
