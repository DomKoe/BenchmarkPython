"""Refuse component headers and manifest entries that would be silently misread."""
import math
from functools import lru_cache
from pathlib import Path

from generator.categories import load_categories

# What label() and the verifier compare: a misspelt word would change a label.
CAPABILITIES = ('separator', 'colon', 'newline', 'structure', 'case')
TRANSFORMS = ('html-escape', 'entity-escape', 'markup', 'suffix')
SENDS = ('cookie', 'environ_header', 'form', 'form_key', 'header', 'header_name', 'json',
         'json_text', 'path', 'query', 'raw_body', 'referer', 'session_header', 'upload')
CHECKS = ('body', 'csv', 'file_created', 'insecure_cookie', 'listener', 'log', 'redirect', 'session',
          'weak_digest', 'weak_random')

# Components that no case uses on purpose: {'kind/name': reason}.
UNUSED = {}


def _is(kind):
    return lambda value, library: isinstance(value, kind)


def _one_of(*words):
    return lambda value, library: isinstance(value, str) and value in words


def _some_of(*words):
    return lambda value, library: isinstance(value, list) and all(v in words for v in value)


def _texts(value, library):
    return isinstance(value, list) and all(isinstance(v, str) for v in value)


def _text_or_texts(value, library):
    return isinstance(value, str) or _texts(value, library)


def _transform(value, library):
    return _some_of(*TRANSFORMS)([value] if isinstance(value, str) else value, library)


def _component(kind):
    return lambda value, library: value in library.names(kind)


@lru_cache(maxsize=None)
def _categories():
    """Read once: parsing the file for every header takes seconds."""
    return frozenset(load_categories())


def _category(value, library):
    return isinstance(value, str) and value in _categories()


def _probe(value, library):
    """A sink's probe. Payloads may be any type."""
    return (isinstance(value, dict) and set(value) <= {'payload', 'benign', 'check', 'expect'}
            and value.get('check', 'body') in CHECKS)


def _probes(value, library):
    """A source's probes, by category."""
    return (isinstance(value, dict) and set(value) <= _categories()
            and all(_probe(v, library) for v in value.values()))


BOOL, TEXT = _is(bool), _is(str)
CANNOT_CARRY = _some_of(*CAPABILITIES)

# For each kind: (required keys, {allowed key: is the value good?}).
SCHEMA = {
    'sources': (('controllable', 'send'), {
        'controllable': BOOL, 'send': _one_of(*SENDS), 'cannot_carry': CANNOT_CARRY,
        'cross_site': BOOL, 'encodes_markup': BOOL, 'handler': _component('handlers'),
        'helper': _component('helpers'), 'framework': _one_of('fastapi'),
        'signature': _texts, 'index_query': BOOL, 'asynchronous': BOOL,
        'only_categories': lambda v, lib: _texts(v, lib) and set(v) <= _categories(),
        'probe': _probes, 'route_suffix': TEXT,
        # What the template leaves behind: 'param' unless it says otherwise.
        'gives': _one_of('bar', 'stream'), 'flag': TEXT}),
    'flows': (('taint',), {
        'taint': _one_of('preserves', 'drops'), 'transform': _transform,
        'cannot_carry': CANNOT_CARRY, 'direct': BOOL, 'helper': _component('helpers'),
        'probe_padding': TEXT}),
    'sinks': (('category', 'safety'), {
        'category': _category, 'safety': _one_of('safe', 'unsafe'),
        'decides': _one_of('flow', 'sink'), 'framework': _one_of('fastapi'),
        'probe': _probe, 'undone_probe': _probe, 'attacks': _is(list),
        'error_text': _text_or_texts, 'success_text': TEXT, 'raises': _texts,
        'kind': _one_of('yaml', 'pickle'), 'rejects_all': BOOL,
        'needs': CANNOT_CARRY, 'needs_cross_site': BOOL,
        'neutralised_by': _some_of(*TRANSFORMS), 'undone_by': _some_of(*TRANSFORMS),
        'takes_flag': _one_of('sink0', 'set_cookie')}),
    'handlers': ((), {'stores_client_data': BOOL}),
    'helpers': ((), {'module': TEXT}),
    'pages': ((), {}),
}


def _check_keys(where, header, allowed, library):
    for key, value in header.items():
        if key not in allowed:
            raise ValueError(f'{where}: unknown key {key!r}')
        if not allowed[key](value, library):
            raise ValueError(f'{where}: bad value for {key}: {value!r}')


def check_component(component, library):
    where = f'{component.kind}/{component.name}'
    required, allowed = SCHEMA[component.kind]
    header = component.meta
    if not isinstance(header, dict):
        raise ValueError(f'{where}: the header is not a mapping')
    override = header.get('exploitability')
    if override is not None and component.kind in ('sources', 'flows', 'sinks'):
        if not isinstance(override, dict):
            raise ValueError(f'{where}: bad value for exploitability: {override!r}')
        _check_keys(f'{where} exploitability', override, allowed, library)
        header = {k: v for k, v in header.items() if k != 'exploitability'}
    _check_keys(where, header, allowed, library)
    for key in required:
        if key not in header:
            raise ValueError(f'{where}: missing key {key!r}')


PARAMS = ('flow0', 'sink0', 'image', 'cookie', 'constant')     # what the templates read
TEMPLATES = Path(__file__).resolve().parent / 'templates'


def _header(value, library):
    return isinstance(value, str) and (TEMPLATES / f'header-{value}.txt').is_file()


def _params(value, library):
    return isinstance(value, dict) and set(value) <= set(PARAMS)


MANIFEST = {'extends': TEXT, 'release': _is(dict), 'cases': _is(list)}
RELEASE = {'suite': TEXT, 'framework': _one_of('fastapi'), 'version': TEXT, 'date': TEXT,
           # model.LABEL_RULES
           'labelling': _one_of('pattern', 'exploitability')}
CASE = {'number': lambda v, lib: type(v) is int, 'group': TEXT, 'source': TEXT, 'flow': TEXT,
        'sink': TEXT, 'page': TEXT, 'default': TEXT, 'params': _params, 'header': _header}
CASE_REQUIRED = ('number', 'group', 'source', 'flow', 'sink', 'page')


def _positive(value, library):
    return type(value) is int and value > 0


def _axis(value, library):
    """One list of a matrix. A repeated name would make the same case twice."""
    return (isinstance(value, list) and bool(value) and all(isinstance(v, str) for v in value)
            and len(value) == len(set(value)))


# A matrix entry: every source with every flow and sink, numbered from 'start'.
AXES = ('source', 'flow', 'sink')                   # slowest first
MATRIX = {**{key: ok for key, ok in CASE.items() if key != 'number'},
          'start': _positive, 'count': _positive, **{key: _axis for key in AXES}}
MATRIX_REQUIRED = ('start', 'count', 'group', *AXES, 'page')


def is_matrix(entry):
    return 'start' in entry or 'count' in entry


def _check_matrix(name, position, entry):
    where = f"{name}: matrix {'at ' + str(entry['start']) if 'start' in entry else f'in entry {position}'}"
    _check_keys(where, entry, MATRIX, None)
    _require(where, entry, MATRIX_REQUIRED)
    made = math.prod(len(entry[key]) for key in AXES)
    if entry['count'] != made:
        raise ValueError(f"{where}: count is {entry['count']}, but the lists make {made} cases. "
                         "To keep the existing numbers, append only to the end of 'source'; "
                         "for a new flow or sink, add a new matrix")


def _require(where, mapping, keys):
    for key in keys:
        if key not in mapping:
            raise ValueError(f'{where}: missing key {key!r}')


def check_release(name, release):
    _require(f'{name} release', release, ('version', 'date'))


def check_manifest(name, data, case_fields):
    if not isinstance(data, dict):
        raise ValueError(f'{name}: not a mapping')
    assert set(case_fields) == set(CASE), 'the schema and Case differ'
    _check_keys(name, data, MANIFEST, None)
    _require(name, data, ('cases',))
    _check_keys(f'{name} release', data.get('release', {}), RELEASE, None)
    for position, entry in enumerate(data['cases'], 1):
        if not isinstance(entry, dict):
            raise ValueError(f'{name}: entry {position} is not a mapping')
        if is_matrix(entry):
            _check_matrix(name, position, entry)
            continue
        where = f"{name}: case {entry.get('number', f'at entry {position}')}"
        _check_keys(where, entry, CASE, None)
        _require(where, entry, CASE_REQUIRED)


def unused_components(library, cases, allowed=UNUSED):
    """Components no case uses, and listed exceptions that are used after all."""
    used = set()
    for case in cases:
        used |= {f'sources/{case.source}', f'flows/{case.flow}', f'sinks/{case.sink}',
                 f'pages/{case.page}'}
        for kind, name in (('sources', case.source), ('flows', case.flow)):
            header = library.get(kind, name).meta
            if header.get('helper'):
                used.add(f"helpers/{header['helper']}")
            if kind == 'sources':
                used.add(f"handlers/{header.get('handler', 'passthrough')}")
    every = {f'{kind}/{name}' for kind in SCHEMA for name in library.names(kind)}
    return (sorted(every - used - set(allowed))
            + [f'{name} (listed as unused, but a case uses it)'
               for name in sorted(used & set(allowed))])
