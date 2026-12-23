# Results of a static analysis tool

Bandit was run over the three suites and scored with BenchmarkUtils. The numbers
below hold for the version named here, with default settings; another
configuration will give other numbers. Semgrep results are not included here,
pending a licence decision.

To reproduce, with Docker:

```sh
verify/score.sh
```

`verify/score.sh --semgrep` also runs Semgrep. Its rules have their own licence,
the [Semgrep Rules License v1.0](https://semgrep.dev/legal/rules-license): check
that it covers your use, and what you do with the results, before using the flag.

Rates by source, flow and sink are in [tool-breakdown.md](tool-breakdown.md), a
copy of the `breakdown.md` the script writes without `--semgrep`.

Raw output, scorecards, `summary.md`, `disagreements.csv` and `sample.csv` are
written to `verify/out/tools/`, which is not committed. The script is run on
demand, not in CI.

## What was run

| | |
|---|---|
| Bandit | 1.9.4 (`bandit[sarif]`), all built-in checks, no configuration file |
| Scorer | BenchmarkUtils commit `347a6689dcdd784397ca862a25b6b10fe1c37947` with [categories.patch](benchmarkutils/categories.patch) |
| Expected results | `expectedresults-0.4.csv`, `expectedresults-experimental-0.1.csv`, `expectedresults-fastapi-0.1.csv` |

- The containers run without network access. The tool and the scorer are
  fetched when the images are built.
- Bandit sees only the case files of one suite (`testcode*/`), not
  `helpers/` or the applications.
- Every case file was scanned and Bandit reported no scan error; the script
  stops otherwise. It also stops if the scorer's verdict for any case differs
  from a separate reading of the tool's own output.

## How to read the numbers

A case counts as reported only if a finding in its file has the CWE of the
case's category. TP and FN are vulnerable cases reported and not reported, FP
and TN safe cases reported and not reported. TPR is TP / (TP + FN), FPR is
FP / (FP + TN). A tool that reports all cases of a category, or none, has a
difference of zero.

**What the scorer cannot score**

- Unpatched BenchmarkUtils does not define `ssrf`, `ssti` or `nosqli`, so it
  cannot score the experimental suite. The patch adds them.
- A finding under another CWE than the category's is ignored, even when it points
  at the right line. This decides several zeros: `eval` and `exec` are reported
  as CWE 78 and not 94, weak hashes as 327 and not 328, and the XML and YAML
  checks as 20 and not 611 or 502. The tables of ignored findings list these.
- For case numbers from 10001 the scorer reads the number without its first
  digit. Within the FastAPI suite the numbers stay unique, so its results are
  unaffected; the suites are scored one at a time.

**Rules that report a construct.** Some rules report an import or a call whatever
reaches it, for example Bandit's `B404` (`import subprocess`) and `B301`
(`pickle.loads`). They count for safe and vulnerable cases alike.

## Overall

| Tool | Suite | Cases | TP | FN | FP | TN | TPR | FPR | Mean of categories: TPR / FPR / difference |
|---|---|---|---|---|---|---|---|---|---|
| Bandit | main | 1547 | 152 | 432 | 79 | 884 | 26.0% | 8.2% | 24.5% / 15.9% / +8.6 |
| Bandit | experimental | 94 | 0 | 32 | 0 | 62 | 0.0% | 0.0% | 0.0% / 0.0% / +0.0 |
| Bandit | fastapi | 297 | 24 | 102 | 50 | 121 | 19.0% | 29.2% | 26.9% / 16.8% / +10.1 |

## Per category

### Bandit 1.9.4, main suite (1547 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| cmdi | 78 | 33 | 0 | 30 | 0 | 100.0% | 100.0% | +0.0 | `B404`, `B602`, `B603`, `B607` |
| codeinj | 94 | 0 | 28 | 0 | 45 | 0.0% | 0.0% | +0.0 | none reported |
| deserialization | 502 | 17 | 9 | 11 | 37 | 65.4% | 22.9% | +42.5 | `B301`, `B403` |
| hash | 328 | 0 | 71 | 0 | 80 | 0.0% | 0.0% | +0.0 | none reported |
| ldapi | 90 | 0 | 33 | 0 | 34 | 0.0% | 0.0% | +0.0 | none reported |
| pathtraver | 22 | 0 | 69 | 0 | 113 | 0.0% | 0.0% | +0.0 | none reported |
| redirect | 601 | 0 | 26 | 0 | 40 | 0.0% | 0.0% | +0.0 | none reported |
| securecookie | 614 | 0 | 30 | 0 | 31 | 0.0% | 0.0% | +0.0 | none reported |
| sqli | 89 | 25 | 0 | 38 | 0 | 100.0% | 100.0% | +0.0 | `B608` |
| trustbound | 501 | 0 | 33 | 0 | 36 | 0.0% | 0.0% | +0.0 | none reported |
| weakrand | 330 | 77 | 22 | 0 | 227 | 77.8% | 0.0% | +77.8 | `B311` |
| xpathi | 643 | 0 | 55 | 0 | 139 | 0.0% | 0.0% | +0.0 | none reported |
| xss | 79 | 0 | 31 | 0 | 58 | 0.0% | 0.0% | +0.0 | none reported |
| xxe | 611 | 0 | 25 | 0 | 44 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 152 | 432 | 79 | 884 | 26.0% | 8.2% | +17.8 | |
| **mean of categories** | | | | | | 24.5% | 15.9% | +8.6 | |

Findings the scorer ignores for Bandit, main suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B102` | 78 | codeinj 37 |
| `B307` | 78 | codeinj 36 |
| `B314` | 20 | xpathi 57, xxe 3 |
| `B317` | 20 | xxe 58 |
| `B318` | 20 | xxe 58 |
| `B324` | 327 | hash 71 |
| `B405` | 20 | xpathi 57, xxe 3 |
| `B406` | 20 | xxe 58 |
| `B408` | 20 | xxe 58 |
| `B506` | 20 | deserialization 16 |

### Bandit 1.9.4, experimental suite (94 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| nosqli | 943 | 0 | 12 | 0 | 23 | 0.0% | 0.0% | +0.0 | none reported |
| ssrf | 918 | 0 | 10 | 0 | 19 | 0.0% | 0.0% | +0.0 | none reported |
| ssti | 1336 | 0 | 10 | 0 | 20 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 0 | 32 | 0 | 62 | 0.0% | 0.0% | +0.0 | |
| **mean of categories** | | | | | | 0.0% | 0.0% | +0.0 | |

Findings the scorer ignores for Bandit, experimental suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B310` | 22 | ssrf 12 |

### Bandit 1.9.4, fastapi suite (297 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| cmdi | 78 | 10 | 0 | 18 | 0 | 100.0% | 100.0% | +0.0 | `B404`, `B602`, `B603`, `B607` |
| codeinj | 94 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| deserialization | 502 | 5 | 5 | 2 | 9 | 50.0% | 18.2% | +31.8 | `B301`, `B403` |
| hash | 328 | 0 | 8 | 0 | 5 | 0.0% | 0.0% | +0.0 | none reported |
| ldapi | 90 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| pathtraver | 22 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| redirect | 601 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| securecookie | 614 | 0 | 4 | 0 | 5 | 0.0% | 0.0% | +0.0 | none reported |
| sqli | 89 | 5 | 0 | 30 | 0 | 100.0% | 100.0% | +0.0 | `B608` |
| weakrand | 330 | 4 | 0 | 0 | 5 | 100.0% | 0.0% | +100.0 | `B311` |
| xpathi | 643 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| xss | 79 | 0 | 25 | 0 | 10 | 0.0% | 0.0% | +0.0 | none reported |
| xxe | 611 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 24 | 102 | 50 | 121 | 19.0% | 29.2% | -10.2 | |
| **mean of categories** | | | | | | 26.9% | 16.8% | +10.1 | |

Findings the scorer ignores for Bandit, fastapi suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B102` | 78 | codeinj 7 |
| `B307` | 78 | codeinj 14 |
| `B314` | 20 | xxe 7 |
| `B317` | 20 | xxe 7 |
| `B318` | 20 | xxe 7 |
| `B324` | 327 | hash 8 |
| `B405` | 20 | xxe 7 |
| `B406` | 20 | xxe 7 |
| `B408` | 20 | xxe 7 |
| `B506` | 20 | deserialization 7 |

## Hand review of disagreements

695 disagreements between Bandit and a label were found. 20 were reviewed by
reading the case. They were chosen by `verify/score.py`: half reported safe cases
and half unreported vulnerable ones, spread over suites and categories in an
order fixed by a hash, so the choice is the same on every run. Case 657 is left
out. The sample is small and not proportional to category size; it tests the
labels and does not measure the tool. `verify/run.sh` confirms the label of all
of them; for the safe ones this means that the attacks it sends do not succeed.

| Verdict | Cases |
|---|---|
| label correct | 14 |
| label correct; CWE differs | 5 |
| known open question | 1 |
| label wrong | 0 |

No label was changed.

### Sample

| Case | Suite | Category | Label / tool | Verdict | Reason |
|---|---|---|---|---|---|
| 10048 | fastapi | cmdi | safe / reported | label correct | The value is a separate argument, `echo "$1"`. `B404` reports the import and `B603` every `subprocess` call without `shell=True`. |
| 00923 | main | xss | vulnerable / not reported | label correct | Reflected XSS from the raw query string; a payload without spaces passes `split`. No finding. |
| 10210 | fastapi | deserialization | safe / reported | label correct | `gather` returns the constant `'pearl'`. `B301` reports every `pickle.loads`. |
| 01251 | main | xxe | vulnerable / not reported | label correct; CWE differs | External entities are switched on. The XML rules report CWE 20, not 611. |
| 01244 | main | cmdi | safe / reported | label correct | The value is `'12345'` from the session, assuming the session cookie cannot be forged (see below). `B603` reports every `subprocess` call without `shell=True`. |
| 10272 | fastapi | securecookie | vulnerable / not reported | label correct | The cookie is set with `secure=False`. No finding. |
| 01393 | main | sqli | safe / reported | label correct | `read` returns the other field, `'cedar'`. `B608` reports SQL built with an f-string. |
| 00425 | main | codeinj | vulnerable / not reported | label correct; CWE differs | The slice leaves exactly the client value in `exec`. `B102` reports CWE 78, not 94. |
| 01422 | main | deserialization | safe / reported | label correct | The helper module returns the constant `'linen'`. `B301` reports every `pickle.loads`. |
| 00092 | main | pathtraver | vulnerable / not reported | label correct | The form value is joined to the directory without a check. No finding. |
| 10030 | fastapi | sqli | safe / reported | label correct | The column name comes from a fixed dictionary. `B608` reports the f-string. |
| 10213 | fastapi | deserialization | vulnerable / not reported | label correct; CWE differs | `yaml.Loader` on a form value. `B506` reports CWE 20, not 502. |
| 10052 | fastapi | cmdi | safe / reported | label correct | The value is quoted with `shlex.quote`. `B603` reports every `subprocess` call without `shell=True`. |
| 01277 | main | redirect | vulnerable / not reported | known open question | Redirect to a value from a JSON body. The request is accepted only as `application/json`, which another site cannot send without a CORS preflight. See the cross-site question below. No finding. |
| 10211 | fastapi | deserialization | safe / reported | label correct | `bar` is the constant `'SomeOKString'`. `B301` reports every `pickle.loads`. |
| 10147 | fastapi | xpathi | vulnerable / not reported | label correct | The helper module returns the client value, which is put into an XPath string. No finding. |
| 01340 | main | cmdi | safe / reported | label correct | `7 * 18 + 106` is over 200, so the constant is always taken. `B602` reports `shell=True`. |
| 10182 | fastapi | xxe | vulnerable / not reported | label correct; CWE differs | External entities are switched on. The XML rules report CWE 20, not 611. |
| 00285 | main | sqli | safe / reported | label correct | The query is parameterised. `B608` reports the f-string, which has no placeholder to fill. |
| 10229 | fastapi | hash | vulnerable / not reported | label correct; CWE differs | SHA-1. `B324` reports CWE 327, not 328. |

### Outside the sample

The sample reached no case of `weakrand`, `ldapi`, `trustbound`, `ssrf`,
`nosqli` or `ssti`. One unreported vulnerable case of each was read in addition,
and each label is correct:

| Case | Category | Why it is vulnerable |
|---|---|---|
| 00025 | weakrand | A remember-me token from `random.normalvariate`. All 22 cases Bandit misses in this category use this function, which `B311` does not report |
| 00265 | ldapi | The value is put into the search filter unescaped |
| 00072 | trustbound | A cookie value becomes a session key |
| 05001 | ssrf | A form value is opened with `urlopen`. `B310` reports the call with CWE 22, not 918 |
| 05055 | nosqli | A JSON value is used as a query condition, so it can be an operator |
| 05028 | ssti | A header value is concatenated into a template string |

### Questions the review raised

- **Cross-site delivery.** Reflected XSS and redirects fed by headers, cookies or
  a JSON body are labelled vulnerable although another site may not be able to
  make a victim send the value. This is recorded as open in the plan and nothing
  was relabelled.
- **Session contents.** `app.secret_key` is a constant in `app.py`. Safe cases
  that rely on a value the server put in the session, such as 01244, assume the
  session cookie is not forged with that key.
