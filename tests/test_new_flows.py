"""Each later flow does what it says to every value, not only to the probes."""
import textwrap

import pytest

from generator.build import load_categories
from generator.model import load_components
from generator.render import render_text

KEEP = ['generator_relay', 'closure_relay', 'queue_relay', 'comprehension_relay',
        'decorator_relay', 'context_manager_relay', 'hex_round_trip']
DROP = ['generator_discard', 'closure_discard', 'queue_discard', 'comprehension_discard']
TEXTS = ['', 'a', ' two words\n', 'é \x00 \x85', 'x' * 10_000]
# hex_round_trip reads text only, which its cannot_carry says
OBJECTS = [None, [], ['a'], True, 0, 1.5, {}, {'a': 'b'}, b'bytes']


def bar(name, value):
    library = load_components()
    names = {'param': value}
    code = render_text(library.get('flows', name).body, {'test': 'BenchmarkTest00001'})
    exec(textwrap.dedent(code), names)
    return names['bar']


def values(name):
    texts = TEXTS + [c['probe']['payload'] for c in load_categories().values()
                     if isinstance(c['probe']['payload'], str)]
    cannot = load_components().get('flows', name).meta.get('cannot_carry', [])
    return texts if 'structure' in cannot else texts + OBJECTS


@pytest.mark.parametrize('name', KEEP)
def test_a_keeping_flow_hands_on_the_value_itself(name):
    for value in values(name):
        assert bar(name, value) == value


@pytest.mark.parametrize('name', DROP)
def test_a_dropping_flow_gives_the_same_constant_for_every_value(name):
    assert {bar(name, value) for value in values(name)} == {'safe'}
