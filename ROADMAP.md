# Roadmap

Independent fork of OWASP Benchmark for Python. Design:
[docs/superpowers/specs/2026-12-22-open-generator-design.md](docs/superpowers/specs/2026-12-22-open-generator-design.md)

Milestones are completed in order. No dates are set. All three are complete; FastAPI was chosen for 3.4.
Open: [case 657](https://github.com/DomKoe/BenchmarkPython/issues/32).
Accepted limit: crawlers cannot send [file uploads](https://github.com/DomKoe/BenchmarkPython/issues/28).

| Milestone | Release | Feature | Done when |
|---|---|---|---|
| 1. Open generator | v0.2 | Component-based generation of the whole suite | The baseline is regenerated from components and CI confirms it |
| 2. Verified labels | v0.3 | Every label checked by execution | No contradicted labels; unverifiable cases are listed |
| 3. Broader coverage | v0.4+ | More flows, categories and frameworks | Each addition is generated and verified |

## Milestone 1: open generator

**1.1 Set up the project foundation.** pytest, CI, a minimum Python version, and runtime dependencies separated from tool dependencies. Confirm the pinned requirements install on the chosen version.
*Done when:* CI installs the app, imports every case and passes on a pull request.

**1.2 State the fork's purpose in the README.** Independent fork, relation to OWASP Benchmark, licence, acknowledgements.
*Done when:* a reader cannot mistake it for the official release.

**1.3 Review known defects before extraction.** Check upstream pull requests #4 (runtime bugs) and #6 (unintended XSS) and issue #9 (crawler header names). Also review whether the added secure cookie cases marked vulnerable are exploitable, since they rely on a request header. Apply what is confirmed, preserving authorship, then tag `baseline-source`.
*Done when:* each reported item is applied or recorded as not reproducible, and the tag exists.

**1.4 Define the component format and generate one category.** SQL injection end to end, all artefacts.
*Done when:* the regenerated SQL injection cases match the existing syntax trees and labels.

**1.5 Extract source components.**
*Done when:* every input channel in the baseline is a component.

**1.6 Extract flow components.**
*Done when:* every data flow is a component marked `preserves` or `drops`.

**1.7 Extract sink components and labelling rules for the other 13 categories.**
*Done when:* all categories have sinks, CWE numbers and a labelling rule.

**1.8 Generate web pages, indexes, expected results, crawler file and OpenAPI spec.**
*Done when:* a test shows every case appears in every artefact.

**1.9 Complete the baseline manifest.**
*Done when:* all 1,230 cases are reproduced, or listed with the reason.

**1.10 Move the 70 added cases into the extended manifest.** Adds their missing web pages, crawler and OpenAPI entries.
*Done when:* all 70 are generated; all but the upload cases are reachable by the crawler ([issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28)).

**1.11 Probe one sample per component.** A minimal check, so a wrong label is not multiplied.
*Done when:* each source, flow and sink appears in at least one confirmed case.

**1.12 Write the contributor guide.**
*Done when:* it walks through adding one sink, from file to generated case.

## Milestone 2: verified labels

**2.1 Build the isolated runner.** Container, loopback only, no outbound network, debug off.
*Done when:* it runs the whole suite and reports per case.

**2.2 Probes for injection categories.** SQL, command, code, LDAP, XPath, XSS.

**2.3 Probes for data handling categories.** Path traversal, deserialization, XXE, open redirect.

**2.4 Checks for property categories.** Weak randomness, hashing, secure cookie, trust boundary.
*Done when (2.2 to 2.4):* every case in these categories is confirmed, contradicted or marked not verifiable with a reason.

**2.5 Resolve contradicted labels.** Fix the component or the label, and record each change.
*Done when:* no contradicted label remains and each change is recorded.

**2.6 Run verification in CI and publish the report.**
*Done when:* a wrong label fails the build.

## Milestone 3: broader coverage

**3.1 New sources.** JSON body, file upload, session, WSGI environment (extending those in the 70 added cases).

**3.2 New flows.** Across functions, classes and modules, and asynchronous code.

**3.3 New categories.** First candidates: server-side request forgery, server-side template injection, NoSQL injection. Each needs a matching update in BenchmarkUtils or the score mapping.

**3.4 A second framework.** Choose between FastAPI and Django, then make sources framework-specific.

**3.5 Balance the categories.** Set a minimum number of distinct combinations per category.

Each item in this milestone is done when its cases are generated from components and verified.
