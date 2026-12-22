# Verification results, extended suite 0.2

Produced on 2026-12-22 with `verify/run.sh`: every case is sent a probe inside a
container without network access.

| Outcome | Cases |
|---|---|
| Confirmed | 1,283 |
| Contradicted | 0 |
| Not verifiable | 17 |

Every unsafe sink, controllable source and value-preserving flow was confirmed
by at least one vulnerable case, so each probe path is known to work.

## Reach through the crawler file

Every confirmed vulnerable case was replayed using only its entry in
`data/benchmark-crawler-http.xml`, built the way the BenchmarkUtils crawler
builds requests. All were exercised except these 8 upload cases: 01235, 01245,
01255, 01265, 01275, 01281, 01289 and 01297. JSON cases are now sent; this is
checked with the verifier's model of the crawler, not yet by running the real
crawler.

## What "confirmed" means, and what it does not

- A safe case is confirmed when the probe for its category fails and, if so, a
  harmless request does not return a server error. It shows that this probe does
  not work, not that no attack exists.
- Property categories are checked by observation: the digest length (hashing),
  use of the non-cryptographic `random` functions (randomness), and the `Secure`
  flag (cookies).

## Not verifiable

All 17 read their value from an HTTP header *name*. The probe payload contains
characters a name cannot carry, or needs its letter case preserved. Some are
labelled vulnerable (for example 00654 and 00655, open redirect), and an attack
through a header name looks impossible there. These labels are unchanged and
should be reviewed in milestone 2.

## Observations for review

- **Added secure cookie cases:** confirmed mechanically, but they depend on a
  request header that an attacker normally cannot set on a victim's request.
- **`path_pathlib_read_contained` and `path_pathlib_exists_contained`:** they
  compare a resolved absolute path with a relative one, so they reject every
  input, including valid ones. The "safe" label holds for that reason.
- **Added upload cases:** the BenchmarkUtils crawler cannot send their input. A
  crawler-driven tool will not exercise them, which affects its score. Tracked
  in [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28).
