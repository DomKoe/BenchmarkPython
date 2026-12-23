import pytest

from generator.model import Component, Library, Case, label, load_components
from generator.render import render_text


def library(controllable=True, taint='preserves', transform=None,
            safety='unsafe', decides='flow', neutralised_by=()):
    lib = Library()
    lib.add(Component('sources', 's', {'controllable': controllable}, ''))
    lib.add(Component('flows', 'f', {'taint': taint, 'transform': transform}, ''))
    lib.add(Component('sinks', 'k', {'category': 'xss', 'safety': safety, 'decides': decides,
                                     'neutralised_by': list(neutralised_by)}, ''))
    return lib


CASE = Case(number=1, group='xss-00', source='s', flow='f', sink='k', page='p')


@pytest.mark.parametrize('kwargs, expected', [
    ({}, True),
    ({'controllable': False}, False),
    ({'taint': 'drops'}, False),
    ({'safety': 'safe'}, False),
    ({'transform': 'html-escape', 'neutralised_by': ['html-escape']}, False),
    ({'transform': 'html-escape'}, True),
    ({'decides': 'sink', 'controllable': False, 'taint': 'drops'}, True),
    ({'decides': 'sink', 'safety': 'safe'}, False),
])
def test_label_rule(kwargs, expected):
    assert label(CASE, library(**kwargs)) is expected


def exploitable(source=None, flow=None, sink=None):
    lib = library()
    lib.get('sources', 's').meta.update(source or {})
    lib.get('flows', 'f').meta.update(flow or {})
    lib.get('sinks', 'k').meta.update(sink or {})
    return lib


@pytest.mark.parametrize('parts, expected', [
    ({}, True),
    ({'source': {'cannot_carry': ['separator']}, 'sink': {'needs': ['separator']}}, False),
    ({'source': {'cannot_carry': ['case']}, 'sink': {'needs': ['separator']}}, True),
    ({'source': {'cannot_carry': ['separator']}}, True),
    ({'source': {'cross_site': False}, 'sink': {'needs_cross_site': True}}, False),
    ({'source': {'cross_site': False}}, True),
    ({'sink': {'needs_cross_site': True}}, True),
    ({'source': {'encodes_markup': True}, 'sink': {'needs_cross_site': True, 'category': 'xss'}}, False),
    ({'source': {'encodes_markup': True}, 'sink': {'needs_cross_site': True, 'category': 'redirect'}}, True),
    ({'source': {'exploitability': {'controllable': False}}}, False),
    ({'flow': {'exploitability': {'taint': 'drops'}}}, False),
    ({'sink': {'exploitability': {'safety': 'safe'}}}, False),
])
def test_exploitability_labels(parts, expected):
    assert label(CASE, exploitable(**parts), rule='exploitability') is expected
    assert label(CASE, exploitable(**parts), rule='pattern') is True
    assert label(CASE, exploitable(**parts)) is True


def test_the_override_can_also_make_a_case_vulnerable():
    lib = exploitable(sink={'safety': 'safe', 'exploitability': {'safety': 'unsafe'}})
    assert label(CASE, lib) is False
    assert label(CASE, lib, rule='exploitability') is True


def test_unknown_labelling_rule_is_an_error():
    with pytest.raises(ValueError, match='nope'):
        label(CASE, library(), rule='nope')


def test_missing_parameter_fails_generation():
    import jinja2
    with pytest.raises(jinja2.UndefinedError):
        render_text('name = {@ test @}', {})


def test_unknown_component_is_reported_by_name():
    with pytest.raises(KeyError, match='nope'):
        library().get('sinks', 'nope')


def test_every_xss_and_redirect_sink_asks_who_can_send_the_value():
    library = load_components()
    for name in library.names('sinks'):
        sink = library.get('sinks', name).meta
        if sink['category'] in ('xss', 'redirect'):
            assert sink.get('needs_cross_site'), name
