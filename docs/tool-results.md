# Results of a static analysis tool

Bandit was run over the three suites and scored with BenchmarkUtils, and one
dynamic scanner over the main suite ([below](#dynamic-scan)). The numbers
below hold for the version named here, with default settings; another
configuration will give other numbers. Semgrep results are not included here (issue 66),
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
| Expected results | `expectedresults-0.5.csv`, `expectedresults-experimental-0.1.csv`, `expectedresults-fastapi-0.2.csv` |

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

- Unpatched BenchmarkUtils does not define `ssrf`, `ssti`, `nosqli`,
  `loginjection`, `csvi` or `zipslip`, so it cannot score the experimental
  suite. The patch adds them.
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
| Bandit | main | 1781 | 178 | 479 | 109 | 1015 | 27.1% | 9.7% | 24.9% / 16.7% / +8.1 |
| Bandit | experimental | 241 | 0 | 89 | 0 | 152 | 0.0% | 0.0% | 0.0% / 0.0% / +0.0 |
| Bandit | fastapi | 356 | 37 | 109 | 52 | 158 | 25.3% | 24.8% | 26.2% / 16.8% / +9.4 |

## Per category

### Bandit 1.9.4, main suite (1781 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| cmdi | 78 | 40 | 0 | 40 | 0 | 100.0% | 100.0% | +0.0 | `B404`, `B602`, `B603`, `B607` |
| codeinj | 94 | 0 | 34 | 0 | 56 | 0.0% | 0.0% | +0.0 | none reported |
| deserialization | 502 | 23 | 10 | 20 | 38 | 69.7% | 34.5% | +35.2 | `B301`, `B403` |
| hash | 328 | 0 | 75 | 0 | 84 | 0.0% | 0.0% | +0.0 | none reported |
| ldapi | 90 | 0 | 39 | 0 | 45 | 0.0% | 0.0% | +0.0 | none reported |
| pathtraver | 22 | 0 | 76 | 0 | 123 | 0.0% | 0.0% | +0.0 | none reported |
| redirect | 601 | 0 | 23 | 0 | 66 | 0.0% | 0.0% | +0.0 | none reported |
| securecookie | 614 | 0 | 40 | 0 | 41 | 0.0% | 0.0% | +0.0 | none reported |
| sqli | 89 | 34 | 0 | 49 | 0 | 100.0% | 100.0% | +0.0 | `B608` |
| trustbound | 501 | 0 | 40 | 0 | 47 | 0.0% | 0.0% | +0.0 | none reported |
| weakrand | 330 | 81 | 22 | 0 | 231 | 78.6% | 0.0% | +78.6 | `B311` |
| xpathi | 643 | 0 | 60 | 0 | 151 | 0.0% | 0.0% | +0.0 | none reported |
| xss | 79 | 0 | 29 | 0 | 78 | 0.0% | 0.0% | +0.0 | none reported |
| xxe | 611 | 0 | 31 | 0 | 55 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 178 | 479 | 109 | 1015 | 27.1% | 9.7% | +17.4 | |
| **mean of categories** | | | | | | 24.9% | 16.7% | +8.1 | |

Findings the scorer ignores for Bandit, main suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B102` | 78 | codeinj 39 |
| `B105` | 259 | hash 4 |
| `B307` | 78 | codeinj 46 |
| `B314` | 20 | xpathi 59, xxe 4 |
| `B317` | 20 | xxe 60 |
| `B318` | 20 | xxe 60 |
| `B324` | 327 | hash 71 |
| `B405` | 20 | xpathi 59, xxe 4 |
| `B406` | 20 | xxe 60 |
| `B408` | 20 | xxe 60 |
| `B506` | 20 | deserialization 17 |

### Bandit 1.9.4, experimental suite (241 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| csvi | 1236 | 0 | 16 | 0 | 24 | 0.0% | 0.0% | +0.0 | none reported |
| loginjection | 117 | 0 | 16 | 0 | 24 | 0.0% | 0.0% | +0.0 | none reported |
| nosqli | 943 | 0 | 15 | 0 | 29 | 0.0% | 0.0% | +0.0 | none reported |
| ssrf | 918 | 0 | 13 | 0 | 25 | 0.0% | 0.0% | +0.0 | none reported |
| ssti | 1336 | 0 | 13 | 0 | 26 | 0.0% | 0.0% | +0.0 | none reported |
| zipslip | 22 | 0 | 16 | 0 | 24 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 0 | 89 | 0 | 152 | 0.0% | 0.0% | +0.0 | |
| **mean of categories** | | | | | | 0.0% | 0.0% | +0.0 | |

Findings the scorer ignores for Bandit, experimental suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B310` | 22 | ssrf 17 |

### Bandit 1.9.4, fastapi suite (356 cases)

| Category | CWE | TP | FN | FP | TN | TPR | FPR | TPR − FPR | Rules that score |
|---|---|---|---|---|---|---|---|---|---|
| cmdi | 78 | 10 | 0 | 18 | 0 | 100.0% | 100.0% | +0.0 | `B404`, `B602`, `B603`, `B607` |
| codeinj | 94 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| deserialization | 502 | 5 | 5 | 2 | 9 | 50.0% | 18.2% | +31.8 | `B301`, `B403` |
| hash | 328 | 0 | 9 | 0 | 17 | 0.0% | 0.0% | +0.0 | none reported |
| ldapi | 90 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| pathtraver | 22 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| redirect | 601 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| securecookie | 614 | 0 | 10 | 0 | 10 | 0.0% | 0.0% | +0.0 | none reported |
| sqli | 89 | 13 | 0 | 32 | 0 | 100.0% | 100.0% | +0.0 | `B608` |
| weakrand | 330 | 9 | 1 | 0 | 15 | 90.0% | 0.0% | +90.0 | `B311` |
| xpathi | 643 | 0 | 10 | 0 | 11 | 0.0% | 0.0% | +0.0 | none reported |
| xss | 79 | 0 | 24 | 0 | 20 | 0.0% | 0.0% | +0.0 | none reported |
| xxe | 611 | 0 | 10 | 0 | 18 | 0.0% | 0.0% | +0.0 | none reported |
| **all cases** | | 37 | 109 | 52 | 158 | 25.3% | 24.8% | +0.6 | |
| **mean of categories** | | | | | | 26.2% | 16.8% | +9.4 | |

Findings the scorer ignores for Bandit, fastapi suite:

| Rule | CWE it reports | Cases, by category of the case |
|---|---|---|
| `B102` | 78 | codeinj 7 |
| `B105` | 259 | hash 1 |
| `B307` | 78 | codeinj 14 |
| `B314` | 20 | xxe 7 |
| `B317` | 20 | xxe 7 |
| `B318` | 20 | xxe 7 |
| `B324` | 327 | hash 8 |
| `B405` | 20 | xxe 7 |
| `B406` | 20 | xxe 7 |
| `B408` | 20 | xxe 7 |
| `B506` | 20 | deserialization 7 |

## Dynamic scan

Wapiti 3.3.8, a dynamic scanner, was run against the main suite. It sends
requests to the running application and reads the answers; it sees no source.
To reproduce, with Docker (about an hour):

```sh
verify/dast.sh
```

The application and the scanner run in one container without network access.
Modules: `sql`, `xss`, `exec`, `file`, `redirect`, `xxe`, `ldap` and
`cookieflags`, one category at a time, with every case page as a start address.
A case counts as reported if a finding on its own address is of a kind that
matches its category. These numbers are not comparable with the BenchmarkUtils
scores above: `verify/dast.py` counts them, not BenchmarkUtils.

| Category | TP | FN | FP | TN | TPR | FPR |
|---|---|---|---|---|---|---|
| cmdi | 20 | 20 | 0 | 40 | 50.0% | 0.0% |
| codeinj | 0 | 34 | 0 | 56 | 0.0% | 0.0% |
| deserialization (no module) | 0 | 33 | 0 | 58 | 0.0% | 0.0% |
| hash (no module) | 0 | 75 | 0 | 84 | 0.0% | 0.0% |
| ldapi | 1 | 38 | 3 | 42 | 2.6% | 6.7% |
| pathtraver | 43 | 33 | 0 | 123 | 56.6% | 0.0% |
| redirect | 9 | 14 | 0 | 66 | 39.1% | 0.0% |
| securecookie | 1 | 39 | 0 | 41 | 2.5% | 0.0% |
| sqli | 13 | 21 | 0 | 49 | 38.2% | 0.0% |
| trustbound (no module) | 0 | 40 | 0 | 47 | 0.0% | 0.0% |
| weakrand (no module) | 0 | 103 | 0 | 231 | 0.0% | 0.0% |
| xpathi (no module) | 0 | 60 | 0 | 151 | 0.0% | 0.0% |
| xss | 24 | 5 | 0 | 78 | 82.8% | 0.0% |
| xxe | 0 | 31 | 0 | 55 | 0.0% | 0.0% |
| **all cases** | 111 | 546 | 3 | 1121 | 16.9% | 0.3% |

The scan was run once, before suite 0.5. Its reports were scored again with the
current expected results, after scanning `redirect`, the category with new
cases, once more. The code of the earlier cases did not change.

**Limits of this run**

- Wapiti fills in the parameters of pages and forms. It did not attack the
  cases whose value arrives in a header or a cookie that no page field sets, or
  in a JSON body built by a script, and it does not run scripts.
- Without network access, checks that need a server of the scanner's own cannot
  succeed. Whether that explains the `xxe` result was not examined.
- Wapiti logged at least one request per category as skipped because of network
  issues, and its requests drew some HTTP 500 answers. Neither was followed up.
- `deserialization`, `hash`, `trustbound`, `weakrand` and `xpathi` have no
  module among those run.
- One run, default settings. The experimental and FastAPI suites were not
  scanned.

## Hand review of disagreements

838 disagreements between Bandit and a label were found. 20 were reviewed by
reading the case. They were chosen by `verify/score.py`: half reported safe cases
and half unreported vulnerable ones, spread over suites and categories in an
order fixed by a hash, so the choice is the same on every run. Case 657 is left
out. The sample is small and not proportional to category size; it tests the
labels and does not measure the tool. `verify/run.sh` confirms the label of all
of them; for the safe ones this means that the attacks it sends do not succeed.

| Verdict | Cases |
|---|---|
| label correct | 16 |
| label correct; CWE differs | 4 |
| label wrong | 0 |

No label was changed.

### Sample

| Case | Suite | Category | Label / tool | Verdict | Reason |
|---|---|---|---|---|---|
| 10048 | fastapi | cmdi | safe / reported | label correct | The value is a separate argument, `echo "$1"`. `B404` reports the import and `B603` every `subprocess` call without `shell=True`. |
| 00923 | main | xss | vulnerable / not reported | label correct | Reflected XSS from the raw query string; a payload without spaces passes `split`. No finding. |
| 10210 | fastapi | deserialization | safe / reported | label correct | `gather` returns the constant `'pearl'`. `B301` reports every `pickle.loads`. |
| 05171 | experimental | csvi | vulnerable / not reported | label correct | A form value is written to a CSV cell with `QUOTE_ALL`, and a formula stays a formula. No finding. |
| 01244 | main | cmdi | safe / reported | label correct | The value is `'12345'` from the session, assuming the session cookie cannot be forged (see below). `B603` reports every `subprocess` call without `shell=True`. |
| 01251 | main | xxe | vulnerable / not reported | label correct; CWE differs | External entities are switched on. The XML rules report CWE 20, not 611. |
| 01571 | main | sqli | safe / reported | label correct | The values are bound to placeholders in `IN (...)`. `B608` reports the f-string, which holds only the placeholders. |
| 10272 | fastapi | securecookie | vulnerable / not reported | label correct | The cookie is set with `secure=False`. No finding. |
| 01582 | main | deserialization | safe / reported | label correct | `find_class` refuses every global. `B403` reports the import of `pickle`. |
| 00425 | main | codeinj | vulnerable / not reported | label correct; CWE differs | The slice leaves exactly the client value in `exec`. `B102` reports CWE 78, not 94. |
| 10030 | fastapi | sqli | safe / reported | label correct | The column name comes from a fixed dictionary. `B608` reports the f-string. |
| 00092 | main | pathtraver | vulnerable / not reported | label correct | The form value is joined to the directory without a check. No finding. |
| 10052 | fastapi | cmdi | safe / reported | label correct | The value is quoted with `shlex.quote`. `B603` reports every `subprocess` call without `shell=True`. |
| 10213 | fastapi | deserialization | vulnerable / not reported | label correct; CWE differs | `yaml.Loader` on a form value. `B506` reports CWE 20, not 502. |
| 10211 | fastapi | deserialization | safe / reported | label correct | `bar` is the constant `'SomeOKString'`. `B301` reports every `pickle.loads`. |
| 01751 | main | redirect | vulnerable / not reported | label correct | A query value that starts with `/` is redirected to, and `//other-host` does. No finding. |
| 01340 | main | cmdi | safe / reported | label correct | `7 * 18 + 106` is over 200, so the constant is always taken. `B602` reports `shell=True`. |
| 10147 | fastapi | xpathi | vulnerable / not reported | label correct | The helper module returns the client value, which is put into an XPath string. No finding. |
| 01393 | main | sqli | safe / reported | label correct | `read` returns the other field, `'cedar'`. `B608` reports SQL built with an f-string. |
| 10182 | fastapi | xxe | vulnerable / not reported | label correct; CWE differs | External entities are switched on. The XML rules report CWE 20, not 611. |

### Outside the sample

The sample reached no case of `weakrand`, `hash`, `ldapi`, `trustbound`,
`ssrf`, `nosqli`, `ssti`, `loginjection` or `zipslip`. One unreported vulnerable case of each was read in addition,
and each label is correct:

| Case | Category | Why it is vulnerable |
|---|---|---|
| 00025 | weakrand | A remember-me token from `random.normalvariate`. All 23 cases Bandit misses in this category use this function, which `B311` does not report |
| 00265 | ldapi | The value is put into the search filter unescaped |
| 00072 | trustbound | A cookie value becomes a session key |
| 05001 | ssrf | A form value is opened with `urlopen`. `B310` reports the call with CWE 22, not 918 |
| 05055 | nosqli | A JSON value is used as a query condition, so it can be an operator |
| 05028 | ssti | A header value is concatenated into a template string |
| 10229 | hash | SHA-1. `B324` reports CWE 327, not 328 |
| 05122 | loginjection | A query value is concatenated into a log message, so it can start a new line |
| 05202 | zipslip | A header value becomes the name of an archive entry, which is joined to the directory and written |

### Questions the review raised

- **Cross-site delivery.** Reflected XSS and redirects fed by headers, cookies or
  a JSON body were labelled vulnerable at this review. Decided since (issue 64):
  from main suite 0.5 and FastAPI suite 0.2 they are safe
  ([label-changes.md](label-changes.md)).
- **Session contents.** `app.secret_key` was a constant in `app.py` at this review. Safe cases
  that rely on a value the server put in the session, such as 01244, assume the
  session cookie is not forged with that key. It is now made anew at every start
  (issue 65).
