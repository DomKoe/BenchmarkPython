"""Assemble every artefact of a suite from its manifest."""
import re
from pathlib import Path

from generator.categories import load_categories
from generator.model import ROOT, label, load_components, load_manifest
from generator.render import render_case, render_module, render_page, render_text

TEMPLATES = ROOT / 'templates'


# Names that only mean something inside a Flask application.
FLASK = re.compile(r'\b(flask|make_response|render_template(_string)?|werkzeug)\b')


def _template(name):
    return (TEMPLATES / name).read_text(encoding='utf-8')


def layout(release):
    """Where a suite's files go. A release that names no suite is the main one."""
    suite, version = release.get('suite'), release['version']
    infix = f'{suite}-' if suite else ''
    return {'testcode': f'testcode_{suite}' if suite else 'testcode',
            'crawler': f"data/benchmark-crawler-{suite or 'http'}.xml",
            'openapi': f'data/openapi-{suite}.yaml' if suite else 'data/openapi.yaml',
            'metadata': f"data/case-metadata{f'-{suite}' if suite else ''}.csv",
            'results': f'expectedresults-{infix}{version}.csv'}


def results_name(release):
    return layout(release)['results']


def check_handler(case, library, category, rule):
    """Refuse a safe trust boundary case whose handler puts client data in the session."""
    handler = library.get('sources', case.source).meta.get('handler', 'passthrough')
    if (category == 'trustbound' and not label(case, library, rule)
            and library.get('handlers', handler).meta.get('stores_client_data')):
        raise ValueError(f'{case.name}: handler {handler} stores client data in the session, '
                         'so a trust boundary case cannot be safe')


def check_pairing(case, library):
    """Refuse a source, flow and sink that would not run or would be mislabelled."""
    try:
        source = library.get('sources', case.source).meta
        flow = library.get('flows', case.flow)
        sink = library.get('sinks', case.sink)
    except KeyError as error:
        raise ValueError(f'{case.name}: {error.args[0]}') from None

    def refuse(why):
        raise ValueError(f'{case.name}: {case.source}, {case.flow}, {case.sink}: {why}')

    flag, takes = source.get('flag'), sink.meta.get('takes_flag')
    if flag or takes:
        if not (flag and takes and case.flow == 'none'):
            refuse("a flag source, a flag sink and the flow 'none' only go together")
        if takes == 'set_cookie' and flag != 'set_cookie':
            refuse('the sink reads set_cookie, which the source does not set')
        if takes == 'sink0' and (flag == 'set_cookie' or case.params.get('sink0') != flag):
            refuse(f'sink0 must be the flag the source sets, {flag!r}')
        return
    gives = source.get('gives', 'param')
    if case.flow == 'none':
        if gives != 'bar':
            refuse("the flow 'none' needs a source that assigns bar")
    elif gives == 'bar':
        refuse(f'the flow {case.flow!r} needs a source that assigns param')
    # A stream has no text to transform; only some sinks read it.
    if gives == 'stream' and (case.flow != 'direct'
                              or ('value @}' in sink.body and 'io.IOBase' not in sink.body)):
        refuse("a stream needs the flow 'direct' and a sink that reads a stream")
    helper = flow.meta.get('helper')
    code = flow.body + (library.get('helpers', helper).body if helper else '')
    if source.get('asynchronous') and 'asyncio.run(' in code:
        refuse('asyncio.run cannot be called in an async handler')


def build(manifest, library=None):
    """Return {repository relative path: file content} for a manifest."""
    library = library or load_components()
    categories = load_categories()
    release, cases = load_manifest(manifest)
    rule = release.get('labelling', 'pattern')
    paths = layout(release)
    framework = release.get('framework')
    # A suite for another framework has its own module template and index pages.
    template, index_prefix = ((f'module-{framework}.py.j2', f'{framework}-') if framework
                            else ('module.py.j2', ''))
    files, crawler, openapi, results, index = {}, [], [], [], {}
    metadata = ['case,source,flow,sink\n']
    for case in sorted(cases, key=lambda c: c.number):
        check_pairing(case, library)
        sink = library.get('sinks', case.sink).meta
        category = sink['category']
        if case.group.rsplit('-', 1)[0] != category:
            raise ValueError(f'{case.name}: sink {case.sink} does not belong in {case.group}')
        files[f"{paths['testcode']}/{case.name}.py"] = render_case(
            case, library, _template(template), _template(f'header-{case.header}.txt'))
        if library.get('sources', case.source).meta.get('framework') != framework:
            raise ValueError(f'{case.name}: source {case.source} is for another framework')
        # A sink that names no framework is shared.
        if sink.get('framework') not in (None, framework):
            raise ValueError(f'{case.name}: sink {case.sink} is for another framework')
        # Some shared sinks only run under Flask, which shows in their code.
        if framework and FLASK.search(library.get('sinks', case.sink).body):
            raise ValueError(f'{case.name}: sink {case.sink} needs Flask')
        for kind, name in (('sources', case.source), ('flows', case.flow)):
            helper = library.get(kind, name).meta.get('helper')
            module = helper and library.get('helpers', helper).meta.get('module')
            if module:
                path = f'helpers/generated/{module}.py'
                content = render_module(helper, library, _template('header-added.txt'))
                if files.setdefault(path, content) != content:
                    raise ValueError(f'{case.name}: two helpers claim {path}')
        check_handler(case, library, category, rule)
        page, crawler_entry, openapi_entry = render_page(case, library)
        files[f'templates/web/{case.group}/{case.name}.html'] = page
        crawler.append(crawler_entry)
        openapi.append(openapi_entry)
        results.append(f"{case.name},{category},{str(label(case, library, rule)).lower()},"
                       f"{categories[category]['cwe']}\n")
        metadata.append(f'{case.name},{case.source},{case.flow},{case.sink}\n')
        query = library.get('sources', case.source).meta.get('index_query', True)
        link = f'{case.group}/{case.name}' + (f'.html?{case.name}=SafeText' if query else '')
        index.setdefault(category, []).append(f"<li><a href='{link}'>{case.name}</a></li>\n")

    for category, links in index.items():
        files[f'templates/web/{index_prefix}{category}-Index.html'] = render_text(
            _template('index.html.j2'),
            {'title': categories[category]['title'], 'links': ''.join(links)})
    files[paths['crawler']] = render_text(
        _template('crawler.xml.j2'), {**release, 'entries': ''.join(crawler)})
    files[paths['openapi']] = render_text(
        _template('openapi.yaml.j2'), {**release, 'entries': ''.join(openapi)})
    files[paths['metadata']] = ''.join(metadata)
    files[results_name(release)] = (
        '# test name, category, real vulnerability, cwe, Benchmark version: '
        f"{release['version']}, {release['date']}\n" + ''.join(results))
    return files


def manifest_path(name):
    return Path(ROOT / 'manifests' / f'{name}.yaml')
