import pytest

from generator.model import Component, Library, Case, label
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


def test_missing_parameter_fails_generation():
    import jinja2
    with pytest.raises(jinja2.UndefinedError):
        render_text('name = {@ test @}', {})


def test_unknown_component_is_reported_by_name():
    with pytest.raises(KeyError, match='nope'):
        library().get('sinks', 'nope')
