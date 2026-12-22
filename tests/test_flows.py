"""Flows that carry the value across a function, class, module or coroutine."""
import ast
import functools
import textwrap

import pytest

from conftest import ROOT, expected_results
from generator.build import build, load_categories, manifest_path
from generator.generate import differences
from generator.model import Component, load_components, load_manifest
from generator.render import render_text

# kind: (the flow that keeps the value, the flow that drops it)
KINDS = {
    'function': ('function_relay', 'function_constant'),
    'class': ('class_field', 'class_other_field'),
    'module': ('module_relay', 'module_constant'),
    'async': ('async_await', 'async_gather_other'),
}
KEEPING = [keeps for keeps, _ in KINDS.values()]
DROPPING = [drops for _, drops in KINDS.values()]
# Every other string, then what a JSON client could send.
TEXTS = ['', 'a', ' two words\n', 'é \x00 \x85', 'x' * 100_000]
VALUES = TEXTS + [None, [], ['a'], True, 0, 1.5, {}, {'a': 'b'}, b'bytes']


@functools.cache
def suite():
    return (load_components(), load_manifest(manifest_path('extended'))[1],
            build(manifest_path('extended')))


def run_flow(name, value):
    """What the flow and its helper make of value: the handler's bar."""
    library = load_components()
    flow = library.get('flows', name)
    helper = library.get('helpers', flow.meta['helper'])
    context = {'test': 'BenchmarkTest00001'}
    names = {'param': value}
    if not helper.meta.get('module'):
        exec(render_text(helper.body, context), names)
    exec(textwrap.dedent(render_text(flow.body, context)), names)
    return names['bar']


def categories(flow, vulnerable, sinks_that_matter=None):
    library, cases, _ = suite()
    results = expected_results()
    return {results[case.name][0] for case in cases
            if case.flow == flow and results[case.name][1] is vulnerable
            and (sinks_that_matter is None or sinks_that_matter(library.get('sinks', case.sink)))}


def flow_decides(sink):
    return sink.meta['safety'] == 'unsafe' and sink.meta.get('decides', 'flow') == 'flow'


@pytest.mark.parametrize('kind', KINDS)
def test_each_kind_keeps_and_drops_in_six_categories(kind):
    library = suite()[0]
    keeps, drops = KINDS[kind]
    assert library.get('flows', keeps).meta['taint'] == 'preserves'
    assert library.get('flows', drops).meta['taint'] == 'drops'
    assert len(categories(keeps, True)) >= 6
    # A dropping flow proves something only before a sink that would be unsafe.
    assert len(categories(drops, False, flow_decides)) >= 6
    assert categories(keeps, False)


@pytest.mark.parametrize('name', DROPPING)
def test_a_dropping_flow_drops_every_value(name):
    payloads = [c['probe']['payload'] for c in load_categories().values()]
    results = {run_flow(name, value) for value in VALUES + payloads}
    assert len(results) == 1
    constant = results.pop()
    assert isinstance(constant, str) and constant
    assert not any(payload.lower() in constant.lower() for payload in payloads)


@pytest.mark.parametrize('name', KEEPING)
def test_a_keeping_flow_returns_the_value_itself(name):
    assert all(run_flow(name, value) is value for value in VALUES)


def test_the_module_flows_use_a_generated_module():
    library = suite()[0]
    modular = {name for name in library.names('flows')
               if (helper := library.get('flows', name).meta.get('helper'))
               and library.get('helpers', helper).meta.get('module')}
    assert modular == set(KINDS['module'])


def test_the_generated_modules_are_exactly_the_imported_ones():
    built = suite()[2]
    imported = {f'helpers/generated/{alias.name.rsplit(".", 1)[1]}.py'
                for path, text in built.items() if path.startswith('testcode/')
                for node in ast.walk(ast.parse(text)) if isinstance(node, ast.Import)
                for alias in node.names if alias.name.startswith('helpers.generated.')}
    generated = {path for path in built if path.startswith('helpers/generated/')}
    assert generated == imported and generated
    # The import runs inside a handler, so starting the app would not miss a file.
    assert all((ROOT / path).is_file() for path in generated)


def test_a_stale_generated_module_is_reported(tmp_path):
    (tmp_path / 'helpers' / 'generated').mkdir(parents=True)
    (tmp_path / 'helpers' / 'generated' / 'gone.py').write_text('')
    assert differences({}, tmp_path) == ([], ['helpers/generated/gone.py'])


def test_generated_modules_use_no_undefined_names():
    import subprocess
    import sys
    result = subprocess.run(
        [sys.executable, '-m', 'pyflakes', str(ROOT / 'helpers' / 'generated')],
        capture_output=True, text=True)
    assert (result.returncode, result.stdout) == (0, '')


# One case per dropping flow whose sink fails on the constant, so that the
# verifier observes what reaches the sink: case number, constant.
OBSERVED = {1377: 'amber', 1398: 'cedar', 1419: 'linen', 1440: 'pearl'}


@pytest.mark.parametrize('number', OBSERVED)
def test_the_verifier_observes_the_constant_behind_a_helper(number, monkeypatch, tmp_path):
    """In memory, with the sink replaced by a recording line."""
    import dataclasses
    import shutil

    from verify import probe

    # observe() writes to testfiles/, which must not be the repository's.
    for name in ('testfiles', 'helpers/resources'):
        shutil.copytree(ROOT / name, tmp_path / name)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(probe, 'REPO', tmp_path)

    library, cases, _ = suite()
    case = next(case for case in cases if case.number == number)
    assert case.flow in DROPPING

    def observed(case):
        _, source, settings, payload = probe.prepare(case, library, load_categories(),
                                                     'exploitability')
        return probe.sink_input(case, library, source, settings, payload, 'exploitability')

    assert observed(case) == OBSERVED[number]
    keeping = KEEPING[DROPPING.index(case.flow)]
    with pytest.raises(probe.NotObserved, match='depends on'):
        observed(dataclasses.replace(case, flow=keeping))


def test_a_module_helper_of_a_source_is_generated_and_inline_ones_appear_once(tmp_path):
    """No committed case does either, so build a small suite that does."""
    library = load_components()
    library.add(Component('helpers', 'mod', {'module': 'mod'}, 'def keep(v):\n\treturn v\n'))
    library.add(Component('helpers', 'shared', {}, 'def _shared(v):\n\treturn v\n'))
    form = library.get('sources', 'form')
    library.add(Component('sources', 'from_module', {**form.meta, 'helper': 'mod'}, form.body))
    library.add(Component('sources', 'inline', {**form.meta, 'helper': 'shared'}, form.body))
    library.add(Component('flows', 'inline', {'taint': 'preserves', 'helper': 'shared'},
                          '\t\tbar = _shared(param)\n'))
    case = ('- {number: %d, group: sqli-00, source: %s, flow: %s, sink: sqli_string_format,\n'
            '   page: product_form, default: bar}\n')
    manifest = tmp_path / 'm.yaml'
    manifest.write_text("release: {version: '0', date: '2026-01-01'}\ncases:\n"
                        + case % (1, 'from_module', 'assign') + case % (2, 'inline', 'inline'))
    built = build(manifest, library)
    assert 'def keep(v):' in built['helpers/generated/mod.py']
    assert 'def keep(v):' not in built['testcode/BenchmarkTest00001.py']
    assert built['testcode/BenchmarkTest00002.py'].count('def _shared(v):') == 1


# Words that would tell a reader, or a tool, which of the two flows it is looking at.
HINTS = ('relay', 'constant', 'label', 'default', 'fixed', 'safe', 'unsafe', 'other',
         'unused', 'fallback', 'keep', 'drop', 'taint', 'clean', 'result_')


def words(code):
    """The identifiers, module names and string literals of a piece of Python."""
    found = set()
    for node in ast.walk(ast.parse(code)):
        for field in ('id', 'attr', 'name', 'arg', 'asname'):
            if isinstance(getattr(node, field, None), str):
                found.add(getattr(node, field))
        if isinstance(node, ast.Constant) and isinstance(node.value, str):
            found.add(node.value)
    return found


def module_name(flow):
    library = load_components()
    helper = library.get('helpers', library.get('flows', flow).meta['helper'])
    return helper.meta.get('module')


def flow_words(flow):
    """The words the flow and its helper bring into generated code."""
    library = load_components()
    flow_part = library.get('flows', flow)
    context = {'test': 'BenchmarkTest00001'}
    code = textwrap.dedent(render_text(flow_part.body, context)) + '\n' + render_text(
        library.get('helpers', flow_part.meta['helper']).body, context)
    module = module_name(flow)
    return words(code) | ({module} if module else set())


@pytest.mark.parametrize('name', KEEPING + DROPPING)
def test_the_new_flows_carry_no_hint_of_the_label(name):
    assert [word for word in flow_words(name) for hint in HINTS
            if hint in word.lower()] == []


@pytest.mark.parametrize('kind', KINDS)
def test_the_two_flows_of_a_kind_use_the_same_words(kind):
    """In the generated cases and modules; only the module's own name differs."""
    library, cases, built = suite()
    keeps, drops = KINDS[kind]

    def generated(case):
        code = words(built[f'testcode/{case.name}.py'].replace(case.name, 'T'))
        module = module_name(case.flow)
        if module:
            content = built[f'helpers/generated/{module}.py']
            code = {word.replace(module, 'MODULE') for word in code} | words(content)
        return code

    by_place = {(case.source, case.sink, case.flow): case for case in cases
                if case.flow in (keeps, drops)}
    pairs = [(case, by_place[source, sink, keeps])
             for (source, sink, flow), case in by_place.items() if flow == drops]
    assert len(pairs) >= 6
    for dropping, keeping in pairs:
        assert generated(dropping) == generated(keeping), (dropping.name, keeping.name)
