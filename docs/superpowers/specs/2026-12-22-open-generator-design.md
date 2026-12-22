# Design: open test case generator, verified labels, broader coverage

Date: 2026-12-22. Status: approved; milestone 1 implemented on `feat/open-generator`.

## Intent

Build an independently maintained fork of OWASP Benchmark for Python in which
anyone can read how test cases are produced, add to them, and check that the
labels are correct. It builds on the work of the OWASP Benchmark project and
keeps its GPL-3.0 licence, file headers and acknowledgements.

## Priorities

1. Open generator.
2. Labels verified by execution.
3. Broader coverage.

## Goals

- Every generated test case comes from readable component files in the repo.
- Adding a source, data flow or sink means adding one file.
- One definition produces every artefact: Python code, web page, category
  index, expected results, crawler file and OpenAPI spec.
- The same manifest always produces byte-identical output.
- Result files stay in the current format, so BenchmarkUtils scores them.

## Non-goals

- Changing the BenchmarkUtils scoring method.
- Porting to other languages.
- New categories or frameworks before milestones 1 and 2 are complete.

## Anti-goals

- A larger suite whose labels nobody has checked.
- A fork that could be mistaken for the official OWASP project.
- Generated code that is only understandable to the generator.

## Constraints

- GPL-3.0.
- Python 3.12 or newer (existing f-strings need it).
- The app is deliberately vulnerable. It must only run on loopback or inside an
  isolated container, without debug mode.

## Approaches considered

| Approach | Trade-off | Decision |
|---|---|---|
| A. Snippet templates (Jinja2) | Easy to read and contribute to. Components can only be tested through generated code. | **Chosen** |
| B. Composition of real Python functions through syntax tree rewriting | Components can be linted and unit tested. Harder to contribute to, and output is harder to keep natural. | Not chosen |
| C. Cases written by a language model | Fast variety. Not reproducible, and each label needs independent checking. | Not chosen |

## How it works

A test case is `source -> flow -> sink`.

```
generator/
  components/
    sources/   cookie.py.j2, header.py.j2, form.py.j2, ...
    flows/     dictionary_lookup.py.j2, list_shuffle.py.j2, ...
    sinks/     sqli_execute.py.j2, cmdi_subprocess.py.j2, ...
  categories.yaml     # CWE and labelling rule per category
  manifests/
    baseline.yaml     # the existing 1,230 cases
    extended.yaml     # baseline plus additions
  generate.py
```

Each component has a small YAML header: id, imports, what it needs, and
- source: everything tied to the input channel, namely the GET handler part,
  the value read in the POST handler, the web page form, and the crawler and
  OpenAPI entries. The harmless default value comes from the sink or category;
- flow: whether the attacker's value reaches the output (`preserves` or `drops`);
- sink: category, `safe` or `unsafe`, and for unsafe sinks an exploit probe
  (payload and how to recognise success).

**Labelling.** Each category declares one rule.
- Input-driven categories (for example SQL injection): vulnerable only if the
  flow preserves the value and the sink is unsafe.
- Property categories (for example weak randomness, hashing, secure cookie):
  each sink states whether it alone decides the label, or whether the value
  from the flow decides it too. Some added secure cookie cases are of the
  second kind.
- Exceptions (combinations that are not valid or not exploitable) are listed
  explicitly in `categories.yaml`, with the reason.

**Manifest.** Lists each case as number, source, flow, sink and parameters.
Output is rendered from the manifest only; no randomness at generation time.
Number suffixes in existing code (for example `map66646`) are manifest
parameters.
A helper can propose new combinations from a seed and append them to a manifest.

**Bootstrapping.** After the known defects are reviewed (roadmap item 1.3), the
repository is tagged `baseline-source`. Components are extracted from that tag.
The baseline is correct when regenerated code has the same syntax tree as the
tagged files (formatting and comments ignored), with the same labels. Cases that
cannot be reproduced are listed with a reason, not silently dropped. Code and
label differences between the tag and upstream commit `f129148` are recorded.

**Output.** The extended suite is what gets committed to `testcode/` and the
other current paths, so users need no generator to run the benchmark. The
baseline is cases 1 to 1,230, with its own expected results file.
`scoringconfigfile.yaml` points to the extended results file, and the version in
the file name and header follows the release. CI regenerates and fails if the
result differs.

**Comparability.** The baseline suite matches the tagged source, which may
differ from upstream where defects were fixed. The extended suite has a
different case mix, so its scores are reported under its own version number and
are not compared directly with the baseline.

## Verification (priority 2)

A runner starts the app in a container with no outbound network, sends each
case its probe, and checks the oracle.
- Labelled vulnerable: the probe must succeed.
- Labelled safe: the same probe must fail while a harmless request still works.

Outcomes are `confirmed`, `contradicted` or `not verifiable`, never assumed.
Categories without a runtime effect (cookie flags, hashing, randomness) use a
check of the response or of the called API instead. Milestone 1 includes this
for one sample per component; milestone 2 covers every case and runs in CI.

## Testing

pytest for the generator: determinism, labelling rules, baseline equivalence,
and that every case appears in every artefact.

## Open decisions

- Project name. Working assumption: keep the repository name until milestone 1
  is finished, and state at the top of the README that it is an independent fork.
- Whether to offer individual fixes upstream. Default: yes, when small.

## Current state (measured 2026-12-22)

- 1,230 original cases; 100 distinct statements cover 80% of the top-level
  statements, so component extraction looks practical. The top 300 cover only
  92% and 1,164 statements occur once (number suffixes likely explain part of
  this), so some cases may be hard to reproduce.
- The 70 cases added in this fork have code and expected results, but no web
  page, crawler entry or OpenAPI entry.
- No automated tests or CI.
- Pinned requirements have not been tried on the local Python (3.14.4).

## As built (milestone 1)

- A test case's page, crawler entry and OpenAPI entry are one "page layout"
  component. Route handlers and module helpers are small components too.
- File headers are templates, so added cases keep their own.
- No labelling exceptions were needed: the rule reproduces all 1,230 labels.
- BenchmarkUtils cannot send uploads or JSON bodies. Those cases have a crawler
  entry without parameters.
- The probe runner already covers every case, not only one per component.
- Roadmap item 1.10 is partly met: 28 of the 70 added cases (uploads, JSON)
  cannot be exercised by the crawler.
- Sink safety was first inferred from the existing labels, so reproducing them
  is not independent evidence. The probe run is.
