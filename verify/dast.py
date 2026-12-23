"""Score the Wapiti reports of verify/dast.sh against the expected results.

usage: python verify/dast.py REPORTS EXPECTED

A case counts as reported if a finding on its own address is of a kind that
matches the case's category, as the static scorer asks for the CWE to match.
"""
import csv
import json
import re
import sys
from pathlib import Path

# finding name in Wapiti's report -> categories it can stand for
KINDS = {
    'SQL Injection': ('sqli',),
    'Blind SQL Injection': ('sqli',),
    'Reflected Cross Site Scripting': ('xss',),
    'HTML Injection': ('xss',),
    'Command execution': ('cmdi', 'codeinj'),
    'Path Traversal': ('pathtraver',),
    'Open Redirect': ('redirect',),
    'LDAP Injection': ('ldapi',),
    'XML External Entity': ('xxe',),
    'Secure Flag cookie': ('securecookie',),
}
CASE = re.compile(r'BenchmarkTest\d{5}')


def report_files(reports):
    """The reports. The directory was writable by the scanned application, so a
    link in it is not followed."""
    return sorted(path for path in Path(reports).glob('*.json') if not path.is_symlink())


def findings(reports):
    """{(category, case)} of every finding in the reports."""
    found = set()
    for path in report_files(reports):
        for kind, entries in json.loads(path.read_text())['vulnerabilities'].items():
            for entry in entries:
                name = CASE.search(entry.get('path') or '')
                if name:
                    found.update((category, name[0]) for category in KINDS.get(kind, ()))
    return found


def table(expected, found):
    """{category: [TP, FN, FP, TN]}."""
    counts = {}
    for name, category, vulnerable in expected:
        row = counts.setdefault(category, [0, 0, 0, 0])
        reported = (category, name) in found
        row[(0 if reported else 1) if vulnerable else (2 if reported else 3)] += 1
    return counts


def rate(part, whole):
    return f'{100 * part / whole:.1f}%' if whole else 'n/a'


def render(counts):
    lines = ['| Category | TP | FN | FP | TN | TPR | FPR |', '|---|---|---|---|---|---|---|']
    tested = {category for categories in KINDS.values() for category in categories}
    for category, (tp, fn, fp, tn) in sorted(counts.items()):
        name = category if category in tested else f'{category} (no module)'
        lines.append(f'| {name} | {tp} | {fn} | {fp} | {tn} | {rate(tp, tp + fn)} | '
                     f'{rate(fp, fp + tn)} |')
    tp, fn, fp, tn = map(sum, zip(*counts.values()))
    lines.append(f'| **all cases** | {tp} | {fn} | {fp} | {tn} | {rate(tp, tp + fn)} | '
                 f'{rate(fp, fp + tn)} |')
    return '\n'.join(lines) + '\n'


def main(reports, expected):
    with open(expected, newline='') as handle:
        cases = [(row[0], row[1], row[2] == 'true') for row in csv.reader(handle)
                 if row and not row[0].startswith('#')]
    scanned = {path.stem for path in report_files(reports)}
    missing = sorted({category for _, category, _ in cases} - scanned)
    if missing:
        print(f"no report for: {', '.join(missing)}", file=sys.stderr)
        return 1
    text = render(table(cases, findings(reports)))
    summary = Path(reports) / 'summary.md'
    summary.unlink(missing_ok=True)
    summary.write_text(text)
    print(text)
    return 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
