# Verification results, extended suite 0.5

Produced with `verify/run.sh`: every case is sent a probe inside a container
without network access.

| Outcome | Cases |
|---|---|
| Confirmed | 1,754 |
| Contradicted | 0 |
| Not verifiable | 27 |

## Components

Every unsafe sink, controllable source and value-preserving flow should be
confirmed by at least one vulnerable case, so that its probe path is known to
work.

No such case, because all their cases are labelled safe: `sources/header_flag`,
`sources/header_flag_helper`, `sources/header_flag_string`,
`sources/session_flag`, `sinks/cookie_header_string`,
`sinks/path_open_write_alt`, `sinks/xpath_elementpath_apostrophe_check`,
`sinks/xpath_lxml_apostrophe_check`, `sinks/xpath_lxml_variables`.

Vulnerable cases, but none confirmed: none.

Components without a confirmed case of either label: `sources/header_flag`,
`sources/header_flag_helper`, `sources/header_flag_string`,
`sources/session_flag`.

## Reach through the crawler file

Every confirmed vulnerable case is replayed using only its entry in
`data/benchmark-crawler-http.xml`, built the way the BenchmarkUtils crawler
builds requests ([crawler-results.md](crawler-results.md) compares this with
the real crawler). Not exercised: 19.

- The case reads a file upload, which the BenchmarkUtils crawler cannot send;
  see [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28): 01235,
  01245, 01255, 01265, 01275, 01281, 01289, 01297, 01307, 01309, 01311, 01313,
  01315, 01317, 01319, 01321, 01630, 01645, 01769.

## Not verifiable

- Another site cannot make a victim send this value as the attack needs it.
  Labelled safe since 0.5; see [label-changes.md](label-changes.md): 00067,
  00068, 00450, 00451, 00453, 00495, 00496, 00515, 00531, 00532, 00533, 00596,
  00654, 00655, 01178, 01271, 01273, 01277, 01279.
- It reads an HTTP header name, whose letter case the server changes, and this
  probe's payload needs that case. It is labelled vulnerable; whether an attack
  is possible is undetermined: 00657.
- It reads an HTTP header name, whose letter case the server changes, and this
  probe's payload needs that case: 00658, 00659, 00660.
- The victim's request would need a custom header, which another site cannot
  add. Labelled safe since 0.3; see [label-changes.md](label-changes.md):
  01291, 01293, 01295, 01299.

## Safe cases confirmed in another way

Confirmed by observing what the sink receives: 111.

Safe because the sink rejects every input
(`safe_because_every_input_is_rejected`): 29, namely 00009, 00010, 00090,
00091, 00093, 00094, 00181, 00276, 00446, 00448, 00524, 00527, 00528, 00616,
00617, 00664, 00744, 00746, 00747, 00748, 00836, 00919, 00921, 01010, 01011,
01012, 01013, 01112, 01113.

## Experimental suite 0.1

`ssrf`, `ssti`, `nosqli`, `loginjection`, `csvi` and `zipslip`, verified in the
same run and gated on its own list. A verifiable safe case is sent further
attacks besides the probe, and any that works contradicts it.

| Outcome | Cases |
|---|---|
| Confirmed | 241 |
| Contradicted | 0 |
| Not verifiable | 0 |

Not exercised through `data/benchmark-crawler-experimental.xml`: 10.

- The attack is a JSON object, and the BenchmarkUtils crawler sends only
  strings: 05055, 05056, 05057, 05061, 05062, 05063.
- The attack holds a line break. The crawler's JSON body escapes double quotes
  only, so a raw line break makes it invalid: 05125, 05129, 05130, 05137.

### Not verifiable

None.

Safe cases confirmed by observing what the sink receives: 8.

## FastAPI suite 0.2

The second framework, served by `app_fastapi.py`, verified in the same run and
gated on its own list. Requests go through Starlette's test client; see "Over
HTTP" for the run through a server. A verifiable safe case is sent the attacks
of its category and its sink.

| Outcome | Cases |
|---|---|
| Confirmed | 354 |
| Contradicted | 0 |
| Not verifiable | 2 |

Not exercised through `data/benchmark-crawler-fastapi.xml`: 26.

- The value is the last part of the path, which the crawler file only carries
  inside the URL; the verifier's model of the crawler puts an attack into
  parameters, headers and cookies: 10005, 10041, 10066, 10078, 10092, 10106,
  10143, 10170, 10183, 10207, 10230, 10255, 10303, 10314, 10331.
- The case reads a file upload, which the BenchmarkUtils crawler cannot send;
  see [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28): 10032,
  10058, 10082, 10096, 10110, 10123, 10148, 10161, 10187, 10246, 10271.

### Not verifiable

- Another site cannot make a victim send this value. Labelled safe since 0.2;
  see [label-changes.md](label-changes.md): 10089, 10103.

Safe cases confirmed by observing what the sink receives: 24.

## Over HTTP

`verify/run.sh` then probes every suite again with `probe.py --http`: the apps
are served on loopback inside the container, Flask by werkzeug and FastAPI by
uvicorn, and requests are written to a socket. Each case is compared with the
run above: outcome, reach through the crawler file, the number of values
delivered and skipped, and the status and result of every request. A
contradicted case or a difference not listed in `verify/expected.yaml` fails
the run.

| Suite | Cases compared | Confirmed | Not verifiable |
|---|---|---|---|
| extended | 1,780 | 1,754 | 26 |
| experimental | 241 | 241 | 0 |
| fastapi | 356 | 354 | 2 |

Not probed: 00657.

No case differs from the run through the test client.

<!-- Generated by verify/report.py above this line; written by hand below. -->

## The gate

`verify/expected.yaml` lists the cases that are expected to be not verifiable or
not reached by the crawler, each with its reason. `verify/run.sh` fails if a
case is contradicted, or if either set differs from that file in either
direction. CI also regenerates this document and fails if it differs from the
committed one.

## The experimental suite's probes

SSRF is probed against two listeners the verifier starts on loopback, one the
cases may call and one they must not; a connection to the second is the success.
While that suite runs, the verifier refuses every other connection and resolves
no host name but `localhost`. NoSQL injection is probed against `mongomock`, not a MongoDB server, so
what `$eq`, `$regex` and operator objects do is shown for `mongomock` only.

## The crawler model

The verifier builds requests from the crawler file with its own model of the
BenchmarkUtils crawler. `verify/crawl.sh` runs the real one and checks that it
reaches the same cases; see [crawler-results.md](crawler-results.md). A
crawler-driven tool will not exercise the cases the crawler cannot reach, which
affects its score.

## What "confirmed" means, and what it does not

- A vulnerable case is confirmed when the probe for its category works.
- A safe case is confirmed when the probe and every listed attack fail (see
  "Attacks on safe cases") and a harmless request is accepted: the answer has a
  status below 400 and does not contain any error or rejection text the sink
  declares (`error_text`). If the sink declares a `success_text`, the answer must
  contain it. So an attack that fails only because the sink always fails does not
  count.
- Some safe cases are confirmed in a second way, because their sink fails on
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
- The flows that cross a function, class, module or coroutine boundary and drop
  the value are also checked outside the container: each returns the same
  constant for empty, non-text, very long and attack values.
- For the safe YAML cases whose value reaches the sink, a test applies the flow to
  the attack and checks that the unsafe loader would still execute it. Their
  probe therefore fails because of `safe_load`, not because the flow broke it.
- Property categories are checked by observation: the digest length (hashing),
  use of the non-cryptographic `random` functions (randomness), and the `Secure`
  flag (cookies).

## Attacks on safe cases

One failing probe says little, so a safe case is also sent the `attacks` and
`shapes` its category lists in `generator/categories.yaml`, and any its sink
adds. A case that is not verifiable for another reason is not attacked; case 657
is left out by name. `shapes` are values such as `null` or a number, sent to see that nothing
goes wrong; `attacks` are meant to work somewhere. Only a JSON source delivers a
value that is not text; other sources receive its JSON text.

- **Every attack can succeed.** The run fails if a value in `attacks` works
  against no unsafe sink of its category. Where the suite has no sink with the
  right weakness, `verify/witnesses/` holds a small unsafe one that is not part
  of any suite.
- **Enough values arrive.** A source cannot carry every value, so the report
  counts for each attacked case how many different values were sent and how many
  could not be. Fewer than six fails the run unless the case is listed.
- **Deserialization by kind.** A pickle sink and a YAML sink need six attacks
  each that work on what they read.
- **A safe sink must hold on its own.** A case can be safe only because its
  source or flow is. The run also attacks every Flask sink declared safe with the
  value handed straight to it, from a JSON body and from a form field, and fails
  if anything gets through or ends in an error the sink does not declare. The
  FastAPI-only safe sinks are covered by their cases.
- **An error is not a refusal.** If an attack ends in a server error, the case is
  not verifiable unless the source or flow raised before the sink was reached,
  the sink receives no client value, or the sink's header declares that error
  (`raises:`).
- **What the oracles accept.** A redirect counts if a browser would go to the
  other host, however the address is written. Markup counts if any script element
  or event handler carries the marker. A header value that a server would refuse
  is not sent.

The lists are finite. A confirmed safe case has withstood these values, which
does not show that no other attack exists. The browser rules are a model, not a
browser.

## The run over HTTP

The first run uses the frameworks' test clients, which rest on assumptions about
what a server hands to a handler. Comparing the two runs showed where those
assumptions, or the socket client, were wrong. No label changed and no case had
another outcome.

- **Control characters in a header value.** The test-client run refused them
  all. werkzeug hands on every one except CR and LF, and uvicorn (h11) every one
  except NUL, LF, VT, FF and CR. Both runs now send what the server hands on.
  One exception on werkzeug: in a folded header line that ends in a bare LF, the
  LF stays in the value. Neither run sends folded lines.
- **Blanks around a header value.** werkzeug removes the leading ones only, and
  the model now does the same. h11 removes both.
- **A header name or path value that does not arrive.** The server answers such
  a request, but the handler does not get the value: werkzeug drops a name with
  `_` and splits or truncates others, and no `{item:path}` route receives a path
  value with a line break. Such a request still runs the handler, so it counts if it
  succeeds all the same, and as not sent otherwise.

`tests/test_served.py` checks the header models against both servers. The HTTP
client sends one request and, unlike the test client, never sends a cookie the
server set back to the server; it only reads the Flask session from it. The run
over HTTP does not repeat the two gates on the attack lists (the unsafe
counterparts and the direct attacks on safe sinks), which test the lists rather
than the transport. It speaks plain HTTP/1.1, not TLS, and does not try to
model what a browser would send. `BenchmarkTest00657` is sent nothing.

## Observations for review

- **`path_pathlib_read_contained` and `path_pathlib_exists_contained`:** they
  compare a resolved absolute path with a relative one, so they reject every
  input, including valid ones. The "safe" label holds for that reason. The
  `_resolved` variants of these sinks compare against the resolved directory:
  they accept a harmless value and refuse the traversal probe.
- **`path_file_uri_open`:** one of its error branches answers nothing, so
  it declares a `success_text`, which the harmless request must produce.
