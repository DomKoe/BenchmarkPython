# Design: verified labels, broader coverage, and follow-up work

Date: 2026-12-22. Extends
[2026-12-22-open-generator-design.md](2026-12-22-open-generator-design.md).
Status: decisions 1 to 4 chosen by the maintainer; the rest is proposed.

## Intent

Finish milestones 2 and 3 of the roadmap and open issue 10 in one long,
unattended run, leaving `main` green after every merge. When the issues are
done, keep improving how trustworthy and how varied the suite is.

## Starting state (measured 2026-12-22, commit 9168040)

- `generate --check` clean, 20 tests pass, `verify/run.sh`: 1,283 confirmed,
  0 contradicted, 17 not verifiable.
- The probe runner already covers all 1,300 cases, so issues 13 to 16 are
  mostly an audit. Verification is not yet in CI (issue 18).
- 14 vulnerable upload and JSON cases are not exercised by the crawler file.
- BenchmarkUtils has no `ssrf`, `ssti` or `nosqli` category. An unknown id
  makes `BenchmarkScore.calculateScores` fail.

## Decisions

| # | Question | Choice | Alternatives not taken |
|---|---|---|---|
| 1 | Crawler limit (issue 10) | Send JSON cases as `tcType="SPRINGWS"`; accept that uploads are not reachable and track it | Uploads also read a form field (changes what is tested); multipart support in a BenchmarkUtils fork (second repo to maintain) |
| 2 | Labels | Exploitability wins, through a general rule. `expectedresults-0.1.csv` stays frozen | Keep pattern labels and list the cases as not verifiable |
| 3 | New categories | Separate suite with its own results file, plus a BenchmarkUtils patch prepared locally | Fork BenchmarkUtils; use only categories it already has |
| 4 | Authority | Push, open PRs, merge own PRs when CI is green, close issues. PR 24: draft a reply only | Also close PR 24; open PRs only |
| 5 | Second framework (proposed) | FastAPI, as its own suite | Django |
| 6 | NoSQL store (proposed) | `mongomock`, pinned | A real MongoDB (needs a service); a hand-written emulator (a label checked against our own code proves little) |

## Non-goals

- No `v*` GitHub releases. A release here is a version bump in the manifest.
- No change to the code of cases 1 to 1,230, and `baseline-source` never moves.
- Nothing is sent to the upstream repositories.
- No second new framework, and no dependency beyond those the plan names.
