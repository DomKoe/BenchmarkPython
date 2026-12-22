# Plan: run the real BenchmarkUtils crawler (issue 47)

**Goal:** compare what the public BenchmarkUtils crawler sends with the
verifier's model of it (`verify/probe.py`), and correct the model where they
differ.

**Design:**

- `verify/Dockerfile.crawl` builds BenchmarkUtils with Maven from one pinned
  commit. The network is used at build time only. Nothing of it is committed
  here or run on the host.
- `verify/crawl.sh` runs `verify/crawl.py` in that image with the restrictions
  of `verify/run.sh`.
- The apps sit behind a recorder on `127.0.0.1:8443` with a certificate made
  for the run. It keeps each request as it arrived and passes it to the app.
- Two crawls per suite: the crawler file as shipped, and a copy with each
  case's probe payload in place of its default. Only the second tests what an
  attack goes through. Case 657 is removed from both.
- Each request is compared with the model's request for the same entry. For
  the confirmed vulnerable cases the recorded request is then replayed to see
  whether it succeeds.
- The crawler exits 0 when it gives up, so the run checks which cases arrived,
  and crawls again from the one after a case it could not build.

**Tasks:**

- [x] Split `crawler_request` into filling the entry and building the request (tests first).
- [x] Tests for reading, comparing and writing requests and entries, and for resuming a crawl.
- [x] `verify/crawl.py`, `verify/crawl.sh`, the image.
- [x] Run; fix the model or the crawler file generation; update `verify/expected.yaml` and the docs.
- [x] `docs/crawler-results.md`; gates.
