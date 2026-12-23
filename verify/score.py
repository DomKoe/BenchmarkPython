'''Summarise what verify/score.sh produced.

Usage: python3 verify/score.py verify/out/tools

The counts come from the per-case CSV files the BenchmarkUtils scorer writes.
They are checked against the expected results and against an independent reading
of the tools' own output; any difference, unscanned file or scan error stops the
run. Semgrep is summarised only if it was run. Writes summary.md, breakdown.md, disagreements.csv and
sample.csv next to the input.

Only the standard library is used.
'''
import csv
import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

SUITES = {'main': 'testcode', 'experimental': 'testcode_experimental',
          'fastapi': 'testcode_fastapi'}
TOOLS = ('Bandit', 'Semgrep')
# The CWE translations the scorer applies to Semgrep and the cases use.
SEMGREP_CWE = {23: 22, 35: 22, 80: 79, 326: 327, 329: 327, 696: 327, 338: 330}
NOT_IN_REVIEW = {'BenchmarkTest00657'}
PER_TOOL = 20


def number(path):
    match = re.search(r'BenchmarkTest\d+', path)
    return match.group(0) if match else None


def read_csv(path):
    with path.open(newline='', encoding='utf-8') as handle:
        rows = [[cell.strip() for cell in row] for row in csv.reader(handle)]
    return rows[1:]     # the first line is the header


def expected_results(directory):
    path, = directory.glob('expectedresults-*.csv')
    return {row[0]: (row[1], row[2] == 'true', int(row[3])) for row in read_csv(path)}


def bandit_findings(raw, files):
    report = json.loads((raw / 'bandit.json').read_text())
    scanned = {number(name) for name in report['metrics'] if name != '_totals'}
    if report['errors'] or scanned != files:
        sys.exit(f'{raw}: Bandit errors {report["errors"][:3]}, '
                 f'{len(files - scanned)} files not scanned')
    sarif = json.loads((raw / 'bandit.sarif').read_text())
    # The checks above are on the JSON report, the scorer reads the SARIF one,
    # and each comes from its own run of Bandit: they must hold the same findings.
    in_json = Counter((number(r['filename']), r['test_id']) for r in report['results'])
    in_sarif = Counter(
        (number(r['locations'][0]['physicalLocation']['artifactLocation']['uri']), r['ruleId'])
        for run in sarif['runs'] for r in run['results'])
    if in_json != in_sarif:
        differ = sorted((in_json - in_sarif) + (in_sarif - in_json), key=str)
        sys.exit(f'{raw}: Bandit JSON and SARIF reports differ: {differ[:5]}')
    found = {}
    for run in sarif['runs']:
        cwes = {}
        for rule in run['tool']['driver']['rules']:
            tags = [t for t in rule['properties']['tags'] if 'cwe' in t.lower()]
            if tags:
                cwes[rule['id']] = int(re.search(r'\d+', tags[0]).group(0))
        for result in run['results']:
            name = number(result['locations'][0]['physicalLocation']['artifactLocation']['uri'])
            found.setdefault(name, set()).add((result['ruleId'], cwes.get(result['ruleId'])))
    return report, sarif['runs'][0]['tool']['driver'].get('version') or \
        sarif['runs'][0]['tool']['driver'].get('semanticVersion'), found


def semgrep_findings(raw, files):
    report = json.loads((raw / 'semgrep.json').read_text())
    scanned = {number(name) for name in report['paths']['scanned']}
    if report['errors'] or scanned != files:
        sys.exit(f'{raw}: Semgrep errors {report["errors"][:3]}, '
                 f'{len(files - scanned)} files not scanned')
    found = {}
    for result in report['results']:
        cwe = result['extra']['metadata'].get('cwe')
        if cwe:
            first = cwe if isinstance(cwe, str) else cwe[0]
            code = int(re.search(r'\d+', first).group(0))
            cwe = SEMGREP_CWE.get(code, code)
        rule = result['check_id'].removeprefix('rules.python.')
        found.setdefault(number(result['path']), set()).add((rule, cwe))
    return report, report['version'], found


def tools_run(directory):
    '''Bandit always runs; Semgrep only when score.sh was asked for it.'''
    tools = [('Bandit', bandit_findings)]
    if (directory / 'raw' / 'semgrep.json').exists():
        tools.append(('Semgrep', semgrep_findings))
    return tools


def scored(directory, tool, expected):
    '''The scorer's verdict for each case: did the tool report its category?'''
    path, = (directory / 'scorecard').glob(f'Benchmark_v*_Scorecard_for_{tool}*.csv')
    flagged = {}
    for name, category, cwe, real, identified, *_ in read_csv(path):
        assert expected[name] == (category, real == 'true', int(cwe)), (path, name)
        flagged[name] = identified == 'true'
    assert flagged.keys() == expected.keys(), path
    return flagged


def percent(part, whole):
    return f'{100 * part / whole:.1f}%' if whole else 'n/a'


def counts(names, expected, flagged):
    tp = sum(1 for n in names if expected[n][1] and flagged[n])
    fn = sum(1 for n in names if expected[n][1] and not flagged[n])
    fp = sum(1 for n in names if not expected[n][1] and flagged[n])
    tn = sum(1 for n in names if not expected[n][1] and not flagged[n])
    return tp, fn, fp, tn


def table(expected, flagged, found):
    lines = ['| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |',
             '|---|---|---|---|---|---|---|---|---|---|']
    rates = []
    for category in sorted({c for c, _, _ in expected.values()}):
        names = [n for n in expected if expected[n][0] == category]
        cwe = expected[names[0]][2]
        rules = sorted({rule.rsplit('.', 1)[-1] for n in names
                        for rule, code in found.get(n, ()) if code == cwe})
        tp, fn, fp, tn = counts(names, expected, flagged)
        tpr, fpr = tp / (tp + fn), fp / (fp + tn)
        rates.append((tpr, fpr))
        shown = ', '.join(f'`{r}`' for r in rules) or 'none reported'
        lines.append(f'| {category} | {cwe} | {tp} | {fn} | {fp} | {tn} | {percent(tp, tp + fn)} '
                     f'| {percent(fp, fp + tn)} | {100 * (tpr - fpr):+.1f} | {shown} |')
    tp, fn, fp, tn = counts(expected, expected, flagged)
    lines.append(f'| **all cases** | | {tp} | {fn} | {fp} | {tn} | {percent(tp, tp + fn)} '
                 f'| {percent(fp, fp + tn)} | {100 * (tp / (tp + fn) - fp / (fp + tn)):+.1f} | |')
    tpr = sum(r[0] for r in rates) / len(rates)
    fpr = sum(r[1] for r in rates) / len(rates)
    lines.append(f'| **mean of categories** | | | | | | {100 * tpr:.1f}% | {100 * fpr:.1f}% '
                 f'| {100 * (tpr - fpr):+.1f} | |')
    return lines


def other_cwes(expected, found):
    '''Findings whose CWE is not the case's: the scorer ignores them.

    Findings without a CWE (code quality rules) are left out.
    '''
    seen = {}
    for name, findings in found.items():
        category, _, cwe = expected[name]
        for rule, code in findings:
            if code is not None and code != cwe:
                seen.setdefault((rule.rsplit('.', 1)[-1], code), {}).setdefault(category, set()).add(name)
    lines = ['| Rule | CWE it reports | Cases, by category of the case |', '|---|---|---|']
    for (rule, code), by_category in sorted(seen.items(), key=lambda item: item[0]):
        cases = ', '.join(f'{c} {len(n)}' for c, n in sorted(by_category.items()))
        lines.append(f'| `{rule}` | {code} | {cases} |')
    return lines


def sample(disagreements):
    '''PER_TOOL disagreements per tool, the same on every run.

    Cells are (suite, category, direction). The two directions alternate; within
    one, cells are visited in an order fixed by a hash, each giving its next case
    by hash. Case 657 is left out.
    '''
    def key(*parts):
        return hashlib.sha256(' '.join(parts).encode()).hexdigest()

    chosen = []
    for tool in TOOLS:
        cells = {}
        for row in disagreements:
            if row[0] == tool and row[3] not in NOT_IN_REVIEW:
                cells.setdefault((row[1], row[2], row[4]), []).append(row)
        for cell in cells.values():
            cell.sort(key=lambda row: key(tool, row[3]))
        taken, turn = [], 0
        # Both directions alternate, so that neither is crowded out.
        order = {d: sorted((c for c in cells if c[2] == d), key=lambda c: key(tool, *c))
                 for d in ('false positive', 'false negative')}
        while len(taken) < PER_TOOL and any(cells.values()):
            direction = ('false positive', 'false negative')[turn % 2]
            turn += 1
            queue = order[direction]
            while queue and not cells[queue[0]]:
                queue.pop(0)
            if queue:
                cell = queue.pop(0)
                taken.append(cells[cell].pop(0))
                queue.append(cell)
        chosen += taken
    return chosen


KINDS = ('sources', 'flows', 'sinks')


def by_component(expected, flagged, components, kind):
    '''(name, TP, FN, FP, TN) for each source, flow or sink.'''
    index = KINDS.index(kind)
    names = {}
    for case in expected:
        names.setdefault(components[case][index], []).append(case)
    return [(name, *counts(cases, expected, flagged)) for name, cases in sorted(names.items())]


def rate(part, whole):
    return f'{percent(part, whole)} ({part}/{whole})' if whole else 'n/a'


def breakdown(verdicts, expected, components):
    '''The report by component. verdicts: {tool: {case: reported}}, over all suites.'''
    missing = sorted(expected.keys() - components.keys())
    if missing:
        sys.exit(f'no metadata for {missing[:5]}')
    lines = ['# Tool results by source, flow and sink', '',
             f'Written by `verify/score.py` from a run over {len(expected)} cases of the three '
             'suites together. Do not edit; see [tool-results.md](tool-results.md) for the run '
             'and for how a case is scored.', '',
             'TPR is the share of vulnerable cases reported, FPR the share of safe cases '
             'reported. A source or flow is used in several categories, so its rates mix them; '
             'the rates by sink are the cleanest comparison. Small counts say little.', '']
    for tool, flagged in verdicts.items():
        for kind in KINDS:
            lines += [f'## {tool}, by {kind[:-1]}', '',
                      f'| {kind[:-1].title()} | TPR | FPR |', '|---|---|---|']
            lines += [f'| `{name}` | {rate(tp, tp + fn)} | {rate(fp, fp + tn)} |'
                      for name, tp, fn, fp, tn in by_component(expected, flagged, components, kind)]
            lines.append('')
    return '\n'.join(lines)


def main():
    work = Path(sys.argv[1])
    summary, disagreements = [], []
    cases, components, verdicts = {}, {}, {}
    for suite, code in SUITES.items():
        directory = work / suite
        expected = expected_results(directory)
        files = {number(p.name) for p in (directory / 'src' / code).glob('BenchmarkTest*.py')}
        assert files == expected.keys(), suite
        cases.update(expected)
        components.update({row[0]: tuple(row[1:]) for row in read_csv(directory / 'metadata.csv')})
        for tool, read in tools_run(directory):
            _, version, found = read(directory / 'raw', files)
            flagged = scored(directory, tool, expected)
            own = {n: any(c == expected[n][2] for _, c in found.get(n, ())) for n in expected}
            differ = [n for n in expected if own[n] != flagged[n]]
            if differ:
                sys.exit(f'{suite} {tool}: the scorer differs from the raw output for {differ[:5]}')
            verdicts.setdefault(tool, {}).update(flagged)
            summary += [f'### {tool} {version}, {suite} suite ({len(expected)} cases)', '']
            summary += table(expected, flagged, found) + ['']
            summary += [f'Findings the scorer ignores for {tool}, {suite} suite:', '']
            summary += other_cwes(expected, found) + ['']
            for name, (category, real, _) in expected.items():
                if flagged[name] != real:
                    rules = ' '.join(sorted({r.rsplit('.', 1)[-1] for r, c in found.get(name, ())}))
                    disagreements.append((tool, suite, category, name,
                                          'false positive' if flagged[name] else 'false negative', rules))
    (work / 'breakdown.md').write_text(breakdown(verdicts, cases, components), encoding='utf-8')
    (work / 'summary.md').write_text('\n'.join(summary), encoding='utf-8')
    for filename, rows in (('disagreements.csv', disagreements), ('sample.csv', sample(disagreements))):
        with (work / filename).open('w', newline='', encoding='utf-8') as handle:
            writer = csv.writer(handle, lineterminator='\n')
            writer.writerow(['tool', 'suite', 'category', 'case', 'direction', 'rules reported'])
            writer.writerows(rows)
    print(f'{len(disagreements)} disagreements; summary in {work / "summary.md"}')


if __name__ == '__main__':
    main()
