"""usage: add_cases.py notes.py  -- add cases for the sinks in NOTES from scratchpad/sweep.json."""
import collections, hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, '.')
from generator.model import load_components, load_manifest
from generator.build import manifest_path
S = Path('/tmp/claude-1000/s/697660614115/scratchpad')
NOTES = {}
exec(Path(sys.argv[1]).read_text())
rows = json.loads((S / 'sweep.json').read_text())
lib = load_components()
existing = load_manifest(manifest_path('extended'))[1]
number = max(c.number for c in existing) + 1
# Never picked: these change the letter case or are not a client's value.
SKIP_SOURCES = {'header_name', 'constant_value'}
key = lambda *p: hashlib.sha256(' '.join(p).encode()).hexdigest()
used_source = collections.Counter(); used_flow = collections.Counter()
lines = []
def common(values):
    return collections.Counter(values).most_common(1)[0][0] if values else None
for sink, note in NOTES.items():
    meta = lib.get('sinks', sink).meta
    category = meta['category']
    mine = [r for r in rows if r[0] == sink and r[4] == 'confirmed' and r[1] not in SKIP_SOURCES
            and any(c.source == r[1] for c in existing)]
    # The suite's rules for flows: a safe case's attacks must come out intact, and a
    # dropping function, module or async flow needs a keeping partner.
    changing = {'append_suffix', 'split_first_word', 'esapi_escape', 'html_escape',
                'markupsafe_escape'}
    partnered = {'function_constant', 'module_constant', 'async_gather_other', 'class_other_field'}
    mine = [r for r in mine if r[2] not in partnered
            and not (meta['safety'] == 'safe' and r[2] in changing)]
    # Open decisions: no new session-fed case (65), and no vulnerable redirect or XSS
    # case fed by anything but a form field or the query (64).
    mine = [r for r in mine if not r[1].startswith('session')
            and not (category in ('xss', 'redirect') and r[3]
                     and lib.get('sources', r[1]).meta['send'] not in ('form', 'query'))]
    preserving = lambda r: lib.get('flows', r[2]).meta['taint'] == 'preserves'
    if meta['safety'] == 'unsafe':
        groups = [([r for r in mine if r[3] and preserving(r)], 3),
                  ([r for r in mine if not r[3] and not preserving(r)], 2)]
    else:
        groups = [([r for r in mine if not r[3] and preserving(r)], 4)]
    if meta['safety'] == 'unsafe' and meta.get('decides') == 'sink':
        groups = [([r for r in mine if r[3]], 4)]
    for pool, wanted in groups:
        for _ in range(wanted):
            if not pool:
                break
            pick = min(pool, key=lambda r: (used_source[r[1], category], used_flow[r[2], category],
                                             used_source[r[1]], used_flow[r[2]], key(*r[:3])))
            pool.remove(pick)
            _, source, flow, _, _, _ = pick
            for c in used_source, used_flow:
                pass
            used_source[source] += 1; used_source[source, category] += 1
            used_flow[flow] += 1; used_flow[flow, category] += 1
            same = [c for c in existing if c.source == source]
            page = common([c.page for c in same if lib.get('sinks', c.sink).meta['category'] == category]) \
                or common([c.page for c in same])
            default = common([c.default for c in existing if c.page == page and c.default
                              and lib.get('sinks', c.sink).meta['category'] == category]) \
                or common([c.default for c in existing if c.default
                           and lib.get('sinks', c.sink).meta['category'] == category])
            text = lib.get('flows', flow).body + lib.get('sinks', sink).body + lib.get('sources', source).body
            params = {}
            if '{@ flow0 @}' in text: params['flow0'] = str(int(key(str(number), 'f')[:6], 16) % 90000 + 10000)
            if '{@ sink0 @}' in text: params['sink0'] = '1000'
            for name in ('image', 'cookie'):
                if '{@ %s @}' % name in lib.get('pages', page).body:
                    found = common([c.params[name] for c in existing if c.page == page and name in c.params])
                    if found: params[name] = found
            shown = default if re.fullmatch(r'[\w/]+', default or '') else "'" + (default or '').replace("'", "''") + "'"
            p = ', '.join(f"{k}: '{v}'" for k, v in params.items())
            lines.append(f'- {{number: {number}, group: {category}-00, source: {source}, flow: {flow}, '
                         f'sink: {sink}, page: {page}, default: {shown}, params: {{{p}}}, header: added}}')
            number += 1
m = Path('generator/manifests/extended.yaml')
m.write_text(m.read_text().rstrip('\n') + '\n' + '\n'.join(lines) + '\n')
# the review table, the category pages and the next free number
sys.path.insert(0, 'tests')
from test_component_review import SHOWN, UNSHOWN, shown
review = Path('docs/component-review.md')
text = review.read_text()
head, rest = text.split('\n## Sinks\n', 1)
body, sep, tail = rest.partition('\n## ')
table = body.split('\n')
for sink, (verdict_note, bullet) in NOTES.items():
    meta = lib.get('sinks', sink).meta
    claims = ', '.join(f'{k}: {shown(meta[k])}' for k in SHOWN if k in meta and k not in UNSHOWN)
    last = max(i for i, l in enumerate(table) if re.match(r'\| `%s_' % sink.split('_')[0], l))
    table.insert(last + 1, f'| `{sink}` | {claims} | holds | {verdict_note} |')
    page = Path(f"docs/categories/{meta['category']}.md")
    content = page.read_text()
    title = '## Unsafe sinks' if meta['safety'] == 'unsafe' else '## Safe sinks'
    start = content.index(title)
    end = content.index('\n## ', start + len(title))
    block = content[start:end].rstrip('\n') + f'\n- {bullet}\n'
    page.write_text(content[:start] + block + content[end:])
review.write_text(head + '\n## Sinks\n' + '\n'.join(table) + sep + tail)
c = Path('docs/CONTRIBUTING.md'); t = c.read_text()
old = int(re.search(r'start: (\d+), count: 4', t).group(1))
for i in range(4):
    t = re.sub(rf'(?m)^\| {old + i}( +\|)', lambda g: f'| {number + i}{g.group(1)}', t)
t = t.replace(f'start: {old}, count: 4', f'start: {number}, count: 4').replace(f'number: {old}, group: sqli-00', f'number: {number}, group: sqli-00')
c.write_text(t)
print(len(lines), 'cases; next number', number)
