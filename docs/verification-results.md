# Verification results, extended suite 0.3

Produced on 2026-12-22 with `verify/run.sh`: every case is sent a probe inside a
container without network access.

| Outcome | Cases |
|---|---|
| Confirmed | 1,298 |
| Contradicted | 0 |
| Not verifiable | 8 |

Every unsafe sink, controllable source and value-preserving flow was confirmed
by at least one vulnerable case, so each probe path is known to work. The
exceptions are the four sources `header_flag`, `header_flag_helper`,
`header_flag_string` and `session_flag`, and the unsafe sink
`cookie_header_string`: all their cases are now labelled safe.

## Reach through the crawler file

Every confirmed vulnerable case was replayed using only its entry in
`data/benchmark-crawler-http.xml`, built the way the BenchmarkUtils crawler
builds requests. All were exercised except 17:

- 8 upload cases: 01235, 01245, 01255, 01265, 01275, 01281, 01289 and 01297.
- 9 header-name cases: 00610, 00612, 00613, 00615, 00618, 00619, 00620, 00654 and
  00655. Their probe has `/` in a header name, which RFC 9110 does not allow. The
  model of the crawler refuses such names; the real crawler was not tested.

JSON cases are now sent; this is
checked with the verifier's model of the crawler, not yet by running the real
crawler.

## What "confirmed" means, and what it does not

- A vulnerable case is confirmed when the probe for its category works.
- A safe case is confirmed when that probe fails and a harmless request is
  accepted: the answer has a status below 400 and does not contain any error or
  rejection text the sink declares (`error_text`). If the sink declares a
  `success_text`, the answer must contain it. So a probe that fails only
  because the sink always fails does not count. This shows that this probe does
  not work, not that no attack exists.
- 68 safe cases are confirmed in a second way, because their sink fails on
  everything: by the declared source and flow the client value never reaches it,
  so it gets a fixed value such as `bob`, which it cannot process or refuses.
  The verifier renders each of these cases in memory with its sink replaced by a
  line that records the variable the sink reads. It sends the attack, the
  harmless value and a random one. All three must give the same text, without
  the attack in it, and for a source the client controls, the source must have
  received what was sent. The case's detail shows the recorded value. This shows
  that the three values do not reach the sink, not that the sink works: these
  cases never run it on an accepted value. A flow that let only some other,
  particular value through would not be noticed, and neither would one that
  depends on a property all three values share, such as not being empty.
  `list_pop_safe` is such a flow: an empty value gives the sink another fixed
  text. The check also requires that the sink body does not name `param`, `bar`,
  `request` or `session` apart from that one variable.
- A sink that declares `rejects_all` must refuse the harmless request too. Its
  cases are confirmed, and listed in the report under
  `safe_because_every_input_is_rejected`. If it accepts the harmless value, the
  case is contradicted.
- For the safe YAML cases whose value reaches the sink, a test applies the flow to
  the attack and checks that the unsafe loader would still execute it. Their
  probe therefore fails because of `safe_load`, not because the flow broke it.
- Property categories are checked by observation: the digest length (hashing),
  use of the non-cryptographic `random` functions (randomness), and the `Secure`
  flag (cookies).

## Not verifiable

The report gives a reason for each case. There are two groups.

**4 cases that read their value from an HTTP header *name*** (00657 to 00660). The
server changes the letter case of names and does not accept some characters the
probes contain. 00657 is labelled vulnerable; whether an attack is possible there
was not determined.

**4 cookie cases an attacker cannot trigger** (01291, 01293, 01295, 01299). The
victim's request would need a custom header, which another site cannot add. They
are labelled safe since 0.3; see [label-changes.md](label-changes.md).

## Observations for review

- **`path_pathlib_read_contained` and `path_pathlib_exists_contained`:** they
  compare a resolved absolute path with a relative one, so they reject every
  input, including valid ones. The "safe" label holds for that reason. The 29
  cases are listed separately in the report. Cases 01301 to 01306 use the
  `_resolved` variants of these sinks, which compare against the resolved
  directory: they accept a harmless value and refuse the traversal probe.
- **`path_file_uri_open`:** one of its error branches answers nothing, so
  it declares a `success_text`, which the harmless request must produce.
- **Added upload cases:** the BenchmarkUtils crawler cannot send their input. A
  crawler-driven tool will not exercise them, which affects its score. Tracked
  in [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28).
