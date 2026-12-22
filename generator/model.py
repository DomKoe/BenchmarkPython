"""Components, cases, manifests and the labelling rule."""
from dataclasses import dataclass, field
from pathlib import Path

import yaml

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
    if not text.startswith('---\n'):
        raise ValueError(f'{path}: missing YAML header')
    header, body = text[4:].split('\n---\n', 1)
    return Component(kind, path.name.split('.')[0], yaml.safe_load(header) or {}, body)


def load_components(root=ROOT / 'components'):
    library = Library()
    for kind in KINDS:
        for path in sorted((root / kind).glob('*.j2')):
            library.add(parse_component(kind, path))
    return library


def load_manifest(path):
    """Return (release information, cases). A manifest may extend another one."""
    data = yaml.safe_load(Path(path).read_text(encoding='utf-8'))
    release, cases = {}, []
    if 'extends' in data:
        release, cases = load_manifest(Path(path).parent / data['extends'])
    release = {**release, **data.get('release', {})}
    cases += [Case(**entry) for entry in data['cases']]
    numbers = [case.number for case in cases]
    if len(numbers) != len(set(numbers)):
        raise ValueError(f'{path}: duplicate case numbers')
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


def source_loses_attack(source, sink):
    """Does the source lose a property the attack on this sink needs?"""
    return bool(set(sink.get('needs', [])) & set(source.get('cannot_carry', [])))


def victim_cannot_send(source, sink):
    """Must a victim's request carry the attack, and can another site not cause that?"""
    return bool(sink.get('needs_cross_site')) and not source.get('cross_site', True)


def safe_only_by_cross_site(case, library, rule):
    """Is the cross-site condition the one thing that makes this case safe?"""
    if rule != 'exploitability' or not label(case, library):
        return False
    source = meta(library, 'sources', case.source, rule)
    sink = meta(library, 'sinks', case.sink, rule)
    flow = meta(library, 'flows', case.flow, rule)
    return (victim_cannot_send(source, sink) and not source_loses_attack(source, sink)
            and sink.get('decides', 'flow') != 'sink' and _reaches(source, flow, sink))


def _reaches(source, flow, sink):
    """Does a value the client chose arrive at an unsafe sink intact?"""
    return (sink['safety'] == 'unsafe'
            and source['controllable']
            and flow['taint'] == 'preserves'
            and flow.get('transform') not in sink.get('neutralised_by', []))


def label(case, library, rule='pattern'):
    """True if the case is vulnerable. Derived from the components, never stored."""
    sink = meta(library, 'sinks', case.sink, rule)
    if sink['safety'] != 'unsafe':
        return False
    if sink.get('decides', 'flow') == 'sink':
        return True
    source = meta(library, 'sources', case.source, rule)
    flow = meta(library, 'flows', case.flow, rule)
    if rule == 'exploitability' and (
            source_loses_attack(source, sink) or victim_cannot_send(source, sink)):
        return False
    return _reaches(source, flow, sink)
