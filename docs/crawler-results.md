# The real BenchmarkUtils crawler

`verify/probe.py` judges which cases a crawler-driven tool can exercise with
its own model of the BenchmarkUtils crawler. `verify/crawl.sh` runs the real
one and compares.

## Running it

```sh
verify/crawl.sh            # or: verify/crawl.sh <output directory>
```

It needs Docker, and is not part of CI. Building the image needs the network:
it fetches [BenchmarkUtils](https://github.com/OWASP-Benchmark/BenchmarkUtils)
at commit `347a6689dcdd784397ca862a25b6b10fe1c37947` and builds it with Maven
(Java 17; the source formatter the build runs is skipped). The run itself has
no network access, runs as an unprivileged user with every capability dropped,
and serves the apps on `127.0.0.1` only, with a certificate made for that run.
The crawler is started directly with `java -cp`, not through Maven, with
`-Dfile.encoding=UTF-8`.

Per suite it crawls twice: with the generated crawler file, and with a copy in
which each case's probe payload stands in place of the default. Only the second
shows what becomes of an attack. Every request is recorded as it arrives,
compared with the model's request for the same entry (method, path, query,
headers, cookies, body; not `Host`, `User-Agent`, `Accept-Encoding`,
`Connection` and `Content-Length`), and for the confirmed vulnerable cases
replayed to see whether it succeeds. Case 657 is left out of both crawls, and a
request for it would be neither forwarded nor replayed.

Success is judged by that replay, not by the answer the crawler got. During the
crawl itself, the requests of the path traversal cases that read a header name
probably did not succeed: the file their title-cased names can reach is created
by the verifier only afterwards (see
[label-changes.md](label-changes.md#reviewed-and-not-changed)).

`verify/out/crawler.json` records what each case received, per suite and crawl
under `received`: method, path, query, headers, cookies and body, read byte for
byte as latin-1.

The run fails if, in either crawl, a case does not arrive or its request says
something other than the model's; if the cases the real crawler or the model
cannot exercise differ from `not_reached_by_crawler` in `verify/expected.yaml`,
or those given no payload from `not_written_by_crawler`; if a kept cookie
changes an outcome; or if a request for case 657 turns up.

## Results

Run of 2026-12-22.

| Suite | Cases that arrived, generated file | With payloads: written, arrived | Confirmed vulnerable cases | Not exercised |
| --- | --- | --- | --- | --- |
| main | 1546 of 1546 | 1514, 1514 | 583 | 16 |
| experimental | 94 of 94 | 86, 86 | 32 | 6 |
| FastAPI | 297 of 297 | 252, 252 | 126 | 23 |

The crawler accepts all three crawler files. A payload cannot be written into an
entry that has no place for it, or if it is a JSON object, which the crawler
cannot send; this is why the second column is smaller.

The real crawler and the model now exercise the same cases, and no recorded
request says something other than the model's. The cases not exercised are the
upload cases, the cases whose value is part of the path, and those that need a
JSON object.

## Where the model differed, and was corrected

| What the crawler does | What the model did | Effect |
| --- | --- | --- |
| Sends a header name as it is, `/` included | Refused a name RFC 9110 does not allow | Cases 610, 612, 613, 615, 618, 619, 620, 654 and 655 are reached; they were listed as not reached |
| Writes a line break in a header value as a space, in a header name as `?` | Refused the request | Defaults with line breaks can be compared |
| Writes characters U+007F to U+009F, and above U+00FF, as `?` in headers | Sent them, or refused | None on which cases are reached |
| Encodes a form as ISO-8859-1, with `?` above U+00FF | Encoded it as UTF-8 | None on which cases are reached |
| Sends `Content-Type: application/x-www-form-urlencoded` with every `SERVLET` request | Sent none without a body | None on which cases are reached |
| Encodes a cookie with `java.net.URLEncoder`, which keeps `*` and encodes `~` | Did the opposite for those two | None; the server decodes both alike |

No case code, label or crawler file changed.

## What the model leaves out

These depend on the whole crawl, not on one entry:

- The crawler keeps the cookies that answers set, and adds them to later
  requests in a second `Cookie` header. This happened to requests of the main
  suite only. Replaying with and without them changed no outcome among the
  confirmed vulnerable cases. A tool that reads requests from the crawl will
  see them.
- It follows redirects, so some cases make it request a second URL. Every
  request beyond one per case in this run was such a redirect.

Two more limits of the crawler itself:

- It stops at the first entry it cannot turn into a request, for instance a
  query parameter *name* with a space, which it does not encode, and still exits
  with status 0. `verify/crawl.sh` checks which cases arrived and goes on after
  such an entry. No generated entry is of this kind.
- Java with the `POSIX` locale and no `file.encoding` setting reads the file and
  encodes as ASCII: in a trial run, non-ASCII characters arrived as `?`, and in
  a JSON body as U+FFFD.
