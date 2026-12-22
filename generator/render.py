"""Turn cases into file contents."""
import jinja2

from helpers.utils import escape_for_html

# Delimiters that cannot clash with Python f-strings or HTML.
_ENV = jinja2.Environment(
    variable_start_string='{@', variable_end_string='@}',
    block_start_string='{%%', block_end_string='%%}',
    comment_start_string='{##', comment_end_string='##}',
    undefined=jinja2.StrictUndefined, keep_trailing_newline=True, autoescape=False)
_ENV.filters['html'] = escape_for_html
_ENV.filters['xml'] = lambda s: (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                                 .replace('"', '&quot;').replace('\n', '&#10;').replace('\t', '&#9;'))

_CACHE = {}


def render_text(template, context):
    if template not in _CACHE:
        _CACHE[template] = _ENV.from_string(template)
    return _CACHE[template].render(context)


def _component(library, kind, name, context):
    return render_text(library.get(kind, name).body, context)


def _context(case, library):
    source = library.get('sources', case.source).meta
    flow = library.get('flows', case.flow).meta
    context = {'test': case.name, 'group': case.group, 'number': case.number,
               'default': case.default, 'cookie': case.default, 'value': 'param' if flow.get('direct') else 'bar'}
    context.update(case.params)
    context['handler'] = source.get('handler', 'passthrough')
    return context


def render_case(case, library, module_template, header):
    """The Python module for one test case."""
    context = _context(case, library)
    blocks = [_component(library, kind, name, context).strip('\n')
              for kind, name in (('sources', case.source), ('flows', case.flow),
                                 ('sinks', case.sink))]
    helpers = [library.get(kind, name).meta.get('helper')
               for kind, name in (('sources', case.source), ('flows', case.flow))]
    # A module helper is generated on its own; the component that uses it imports it.
    inline = [_component(library, 'helpers', name, context) for name in dict.fromkeys(helpers)
              if name and not library.get('helpers', name).meta.get('module')]
    meta = library.get('sources', case.source).meta
    # Only the FastAPI module template reads these.
    signature = ['request: Request'] + [render_text(entry, context)
                                        for entry in meta.get('signature', [])]
    return render_text(module_template, {
        **context,
        'signature': ', '.join(signature),
        'define': 'async def' if meta.get('asynchronous') else 'def',
        'route_suffix': meta.get('route_suffix', ''),
        'header': header,
        'helper': '\n\n'.join(inline),
        'get_handler': _component(library, 'handlers', context['handler'], context).rstrip(),
        'post_body': '\n\n'.join(block for block in blocks if block),
    })


def render_module(name, library, header):
    """A helper that lives in its own module, so it may not depend on the case."""
    return header + _component(library, 'helpers', name, {})


def render_page(case, library):
    """Return (web page, crawler entry, OpenAPI entry) for one case."""
    body = _component(library, 'pages', case.page, _context(case, library))
    page, rest = body.split('\n%%crawler%%\n')
    crawler, openapi = rest.split('\n%%openapi%%\n')
    return page + '\n', crawler + '\n', openapi + '\n'
