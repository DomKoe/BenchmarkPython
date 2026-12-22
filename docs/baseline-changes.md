# Baseline changes

Differences between upstream commit `f129148` and the tag `baseline-source`, for
test cases 1 to 1,230. Expected results (labels) are unchanged.

| Item | Outcome |
|---|---|
| Upstream PR 4: uninitialised variables, error message text | Applied with original authorship |
| Upstream PR 6: unescaped output in deserialization cases | Applied with original authorship |
| BenchmarkTest00270 referenced an undefined name after PR 6 | Fixed |
| Upstream issue 9: header names that HTTP cannot carry (00654, 00655, 00658 to 00660) | Crawler and web pages now send `whatever` |

## Labels to check by execution (milestone 2)

- **00654, 00655** are labelled vulnerable. The value comes from a header *name*,
  which may not contain `:` or `/`, so an external redirect looks impossible.
- **Other cases reading header names** are subject to the same character limit.
- **Added secure cookie cases** labelled vulnerable rely on a request header
  setting the `Secure` flag. An attacker normally cannot set a victim's request
  headers, so exploitability is debatable. They are not part of the baseline.
