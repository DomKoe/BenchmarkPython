# Milestone 1: Open Generator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Steps use checkbox syntax.

**Goal:** Generate the whole suite from readable component files (roadmap 1.1 to 1.12).

**Architecture:** A manifest lists cases as components plus parameters. Jinja2 templates render code, page, crawler, OpenAPI and index entries. Labels are derived from component attributes, never stored in the manifest.

**Tech Stack:** Python 3.12+, Jinja2 (StrictUndefined), PyYAML, pytest, Docker.

**Spec:** docs/superpowers/specs/2026-12-22-open-generator-design.md

## Global Constraints

- GPL-3.0; keep file headers and acknowledgements. Neutral wording about upstream.
- Deterministic output. Generated files stay at their current paths.
- The app runs only in Docker without outbound network and without `--debug`.
- Work on `feat/open-generator`. No push, merge or issue changes without approval.

## Review Focus

- A component renders with a missing parameter: generation fails.
- A derived label differs from the expected results: reported, never hidden.
- A source the attacker cannot control, or a transformation that neutralises a sink, is labelled safe.
- A hand edit to a generated file: the check command fails.
- A test case in one artefact but not another: tests fail.

## Tasks

### Task 1: Foundation (1.1)
Files: `requirements.txt` (runtime only), `requirements-tools.txt`, `requirements-dev.txt`, `tests/test_app.py`, `.github/workflows/ci.yml`.
- [x] Test: `create app, assert every case in expectedresults has a POST route`.
- [x] Verify pins install in a clean venv; split them; test passes; commit.

### Task 2: README (1.2)
- [x] Add a short "independent fork" section with licence and links; commit.

### Task 3: Known defects (1.3)
- [x] Fetch upstream PR 4 and PR 6, review each change, cherry-pick what is correct (authorship preserved).
- [x] Check upstream issue 9 and the secure cookie labels.
- [x] Record the outcome in `docs/baseline-changes.md`; tag `baseline-source`.

### Task 4: Generator core and SQL injection (1.4)
Files: `generator/{model.py,render.py,generate.py}`, `generator/categories.yaml`, `generator/components/{sources,flows,sinks,pages,helpers}/`, `generator/manifests/`.
Interfaces:
- `load_components(root: Path) -> Library`
- `load_manifest(path: Path) -> list[Case]`; `Case(number, category, bucket, source, flow: list[str], sink, params: dict)`
- `label(case, library) -> bool`: True iff source controllable, no flow drops or neutralises for the category, and sink unsafe; sinks with `decides: sink` ignore source and flow.
- `render_case(case, library) -> str`
- `generate.py --check` exits non-zero if output differs from the tree.
- [x] Tests: label truth table; missing parameter raises; SQL injection cases AST-equal to `baseline-source`; labels equal expected results.
- [x] Implement; commit.

### Task 5: Remaining components (1.5 to 1.7, 1.9)
- [x] Split each case where `param` is final and where `bar` is final; list cases that do not fit.
- [x] Name components by hand; review components used once.
- [x] Test: all 1,230 AST-equal and labels equal, or listed in `generator/exceptions.yaml` with a reason; commit.

### Task 6: Artefacts (1.8)
- [x] Tests: pages, crawler, OpenAPI, indexes and expected results equal `baseline-source` by parsed content, and every case is in each; commit.

### Task 7: Added cases (1.10)
- [x] Add the 70 cases to `extended.yaml`; test all are in every artefact; commit.
- [ ] Partly met: "all 70 reachable by the crawler". 42 are. The 28 upload and
  JSON cases have entries without input, because the BenchmarkUtils crawler
  cannot send files or JSON.

### Task 8: Sample probes (1.11)
Files: `verify/{Dockerfile,run.sh,probe.py}`.
- [x] Each component appears in one case confirmed by execution, or is listed as not verifiable; commit.

### Task 9: Contributor guide and CI (1.12)
- [x] `docs/CONTRIBUTING.md`; CI runs `generate.py --check` and pytest; verify the guide's steps by following them.
