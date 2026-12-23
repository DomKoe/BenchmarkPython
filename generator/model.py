"""Components, cases, manifests and the labelling rule."""
from collections import Counter
from dataclasses import dataclass, field, fields
from itertools import product
from pathlib import Path

from generator.strict_yaml import load as load_yaml
from generator.validate import (AXES, check_component, check_manifest, check_release,
                                is_matrix)

ROOT = Path(__file__).resolve().parent
KINDS = ('handlers', 'helpers', 'sources', 'flows', 'sinks', 'pages')


@dataclass
class Component:
    kind: str
    name: str
    meta: dict
    body: str


class Library:
    def __init__(self):
        self._components = {}

    def add(self, component):
        key = (component.kind, component.name)
        if key in self._components:
            raise ValueError(f'duplicate component {key}')
        self._components[key] = component

    def get(self, kind, name):
        try:
            return self._components[(kind, name)]
        except KeyError:
            raise KeyError(f'no component named {name!r} in {kind}') from None

    def names(self, kind):
        return sorted(name for k, name in self._components if k == kind)


@dataclass
class Case:
    number: int
    group: str          # URL bucket, for example "sqli-00"
    source: str
    flow: str
    sink: str
    page: str
    default: str = ''   # harmless value the web page and crawler send
    params: dict = field(default_factory=dict)
    header: str = 'original'   # file header in templates/header-<name>.txt

    @property
    def name(self):
        return f'BenchmarkTest{self.number:05d}'


def parse_component(kind, path):
    """A component file is a YAML header between '---' lines, then the template."""
    text = path.read_text(encoding='utf-8')
    header, end, body = text[4:].partition('\n---\n')
    if not text.startswith('---\n') or not end:
        raise ValueError(f'{path}: missing YAML header')
    return Component(kind, path.name.split('.')[0], load_yaml(header, path) or {}, body)


def load_components(root=ROOT / 'components'):
    library = Library()
    for kind in KINDS:
        for path in sorted((root / kind).glob('*.j2')):
            library.add(parse_component(kind, path))
    for kind in KINDS:
        for name in library.names(kind):
            check_component(library.get(kind, name), library)
    return library


def expand(entry):
    """The cases of a manifest entry: itself, or every combination of a matrix.

    The source varies slowest and the sink fastest, so appending a source leaves
    the existing numbers alone.
    """
    if not is_matrix(entry):
        return [Case(**entry)]
    shared = {k: v for k, v in entry.items() if k not in ('start', 'count', *AXES)}
    return [Case(number=number, **dict(zip(AXES, names)),
                 **{**shared, 'params': dict(shared.get('params', {}))})
            for number, names in enumerate(product(*(entry[a] for a in AXES)), entry['start'])]


def load_manifest(path):
    """Return (release information, cases). A manifest may extend another one."""
    data = load_yaml(Path(path).read_text(encoding='utf-8'), path)
    check_manifest(Path(path).name, data, [f.name for f in fields(Case)])
    release, cases = {}, []
    if 'extends' in data:
        release, cases = load_manifest(Path(path).parent / data['extends'])
    release = {**release, **data.get('release', {})}
    check_release(Path(path).name, release)     # after 'extends': keys may be inherited
    cases += [case for entry in data['cases'] for case in expand(entry)]
    numbers = [case.number for case in cases]
    repeated = sorted(n for n, times in Counter(numbers).items() if times > 1)
    if repeated:
        raise ValueError(f"{path}: duplicate case numbers: {', '.join(map(str, repeated[:10]))}")
    return release, cases


LABEL_RULES = ('pattern', 'exploitability')


def meta(library, kind, name, rule='pattern'):
    """A component's header; its 'exploitability' part applies only under that rule."""
    if rule not in LABEL_RULES:
        raise ValueError(f'unknown labelling rule {rule!r}')
    header = library.get(kind, name).meta
    if rule == 'exploitability':
        header = {**header, **header.get('exploitability', {})}
    return header


def transforms(flow):
    """What a flow does to the value: a header names one transform or a list."""
    named = flow.get('transform') or []
    return set([named] if isinstance(named, str) else named)


def source_loses_attack(source, flow, sink):
    """Does the source or the flow lose a property the attack on this sink needs?"""
    lost = set(source.get('cannot_carry', [])) | set(flow.get('cannot_carry', []))
    return bool(set(sink.get('needs', [])) & lost)


def victim_cannot_send(source, sink):
    """Must a victim's request carry the attack, and can another site not cause that?"""
    if not sink.get('needs_cross_site'):
        return False
    # A browser percent-encodes '<', '>', '"' and a space in the address another
    # site chooses, such as the Referer: a redirect still works, markup does not.
    encoded = source.get('encodes_markup', False) and sink.get('category') == 'xss'
    return encoded or not source.get('cross_site', True)


def safe_only_by_cross_site(case, library, rule):
    """Is the cross-site condition the one thing that makes this case safe?"""
    if rule != 'exploitability' or not label(case, library):
        return False
    source = meta(library, 'sources', case.source, rule)
    sink = meta(library, 'sinks', case.sink, rule)
    flow = meta(library, 'flows', case.flow, rule)
    return (victim_cannot_send(source, sink) and not source_loses_attack(source, flow, sink)
            and sink.get('decides', 'flow') != 'sink' and _reaches(source, flow, sink))


def _unsafe(flow, sink):
    """Is the sink unsafe for what this flow hands it?

    A transform can make an unsafe sink harmless ('neutralised_by'), or take
    the protection of a safe one away ('undone_by').
    """
    if sink['safety'] != 'unsafe':
        return bool(transforms(flow) & set(sink.get('undone_by', [])))
    return not transforms(flow) & set(sink.get('neutralised_by', []))


def _reaches(source, flow, sink):
    """Does a value the client chose arrive intact at a sink it can exploit?"""
    return source['controllable'] and flow['taint'] == 'preserves' and _unsafe(flow, sink)


def label(case, library, rule='pattern'):
    """True if the case is vulnerable. Derived from the components, never stored."""
    sink = meta(library, 'sinks', case.sink, rule)
    if sink.get('decides', 'flow') == 'sink':
        return sink['safety'] == 'unsafe'
    source = meta(library, 'sources', case.source, rule)
    flow = meta(library, 'flows', case.flow, rule)
    if rule == 'exploitability' and (
            source_loses_attack(source, flow, sink) or victim_cannot_send(source, sink)):
        return False
    return _reaches(source, flow, sink)
