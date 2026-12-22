# Verify over real HTTP (backlog B2, issue 45)

**Goal:** a second verifier mode that serves the apps on loopback inside the
verify container and probes them through a socket, and an account of every
difference from the test-client results.

## Design

- `verify/served.py`: the same client interface `verify/probe.py` already uses
  (`test_client()`, `set_cookie`, `open`, `session_transaction`), backed by a
  real server in a thread of the same process, so the oracles that look at
  process state still work. Flask: werkzeug `make_server(threaded=True)`, as
  `app.run()` serves it. FastAPI: uvicorn on h11. Both on 127.0.0.1, debug off.
  Request bytes are written by hand; only header names in
  `helpers.utils.commonHeaderNames` are added to the case's own.
- The test client's models of a server (header whitespace, header name
  characters, double quoting of a path segment) are not reused to decide what is
  sent; the server decides. CR and LF are never put into a request. A request the
  server answers without calling the application is "cannot send"; a dropped
  connection or a timeout is an error, never a failed attack.
- `python verify/probe.py --http` is a second run in a second container, so no
  state carries over. It reads the first run's reports, writes its own, and
  fails on a contradicted case or on a difference not listed, with its reason,
  under `http:` in `verify/expected.yaml` (both directions). Compared per case:
  outcome, crawler reach, values delivered and skipped, and the status and hit
  of every request.
- Case `BenchmarkTest00657` is left out by name: nothing is sent to it, it is
  recorded as not probed, and nothing is concluded about it.
- The witness and direct-sink gates test the attack lists, not the transport,
  and run in the first mode only.
- uvicorn is pinned in `verify/requirements.txt`; `requirements-dev.txt`
  includes that file so the unit tests run.

## Steps

- [x] Failing tests with tiny fake apps (`tests/test_served.py`): raw header,
  cookie, path and body bytes; server refusal; exceptions of both frameworks;
  session; nothing sent to the case left out; the difference gate both ways.
- [x] `verify/served.py`, `--http` in `probe.py`, `run.sh`, Dockerfile.
- [x] Run in the container, explain each difference; findings follow Task 5.
- [x] Report section, README, CONTRIBUTING, CI, long-run tick.

## Result

No difference remains and no label changed. Three things were corrected in the
verifier: the header-value models of both frameworks, and the socket client's
count of values that never reached a handler. See "The run over HTTP" in
`docs/verification-results.md`.
