"""Write a suite to the repository, or check that the repository matches it.

    python -m generator.generate                  # write every suite
    python -m generator.generate --check          # fail if files differ
"""
import argparse
import re
import sys
from pathlib import Path

from generator import coverage
from generator.build import build, manifest_path, results_name
from generator.model import load_components, load_manifest
from generator.validate import unused_components

REPO = Path(__file__).resolve().parent.parent
# Files the generator owns completely, per suite: any of these it did not produce
# is stale. Case numbers tell the pages of the suites apart. The module helpers
# are shared, and the main suite generates every one that exists.
SUITES = {
    'extended': ('testcode/BenchmarkTest*.py', 'templates/web/*/BenchmarkTest0[0-4]*.html',
                 'helpers/generated/*.py'),
    'experimental': ('testcode_experimental/BenchmarkTest*.py',
                     'templates/web/*/BenchmarkTest0[5-9]*.html'),
    'fastapi': ('testcode_fastapi/BenchmarkTest*.py',
                'templates/web/*/BenchmarkTest[1-9]*.html'),
}


def differences(files, root=REPO, owned=SUITES['extended']):
    """Return (paths whose content differs, stale files nothing generates)."""
    def current(path):
        target = root / path
        if not target.is_file():
            return None
        return target.read_text(encoding='utf-8')     # any line ending

    changed = sorted(p for p, content in files.items() if current(p) != content)
    stale = sorted(str(p.relative_to(root)) for pattern in owned for p in root.glob(pattern)
                   if str(p.relative_to(root)) not in files)
    return changed, stale


def write(files, root=REPO, owned=SUITES['extended']):
    changed, stale = differences(files, root, owned)
    for path in changed:
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(files[path], encoding='utf-8', newline='\n')
    for path in stale:
        (root / path).unlink()
    return changed, stale


def suite_files(name):
    files = build(manifest_path(name))
    if name == 'extended':
        # The baseline keeps its own expected results, so it can be scored alone.
        release, _ = load_manifest(manifest_path('baseline'))
        results = results_name(release)
        files[results] = build(manifest_path('baseline'))[results]
    return files


def coverage_report():
    """The report over every suite; refuses a component that no case uses."""
    library = load_components()
    suites = {name: load_manifest(manifest_path(name))[1] for name in SUITES}
    unused = unused_components(library, [case for cases in suites.values() for case in cases])
    if unused:
        raise ValueError(f"unused components: {', '.join(unused)}")
    return coverage.report(suites, library)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--manifest', help='one manifest name; default: every suite')
    parser.add_argument('--check', action='store_true', help='report differences, write nothing')
    args = parser.parse_args(argv)
    files, owned = {}, ()
    for name in [args.manifest] if args.manifest else SUITES:
        for path, content in suite_files(name).items():
            if files.setdefault(path, content) != content:
                raise ValueError(f'two suites claim {path}')
        owned += SUITES.get(name, SUITES['extended'])
    if not args.manifest:       # only every suite together says what is used
        files[coverage.PATH] = coverage_report()
    changed, stale = (differences if args.check else write)(files, owned=owned)
    verb = 'differ' if args.check else 'written'
    print(f'{len(files)} files generated, {len(changed)} {verb}, {len(stale)} stale')
    if args.check:
        for path in (changed + stale)[:20]:
            print(' ', path)
        return 1 if changed or stale else 0
    return 0


if __name__ == '__main__':
    sys.exit(main())
