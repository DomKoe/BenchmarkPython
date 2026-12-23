# Open redirect (`redirect`, CWE 601)

Suites: Flask (extended) and FastAPI.

The question is whether the client can choose the host a redirect leads to.

## Unsafe sinks

- The value is the redirect target.
- The value only has to start with `/`, which `//other-host` also does.
- The target only has to start with `https://google.com`.

## Safe sinks

- The parsed URL must use `https` and have exactly the host `google.com`.
- The value only selects from a fixed table of targets.
- The value is percent-encoded behind a fixed local path.

## Exceptions and limits

- An attack needs `/`.
- Whether a redirect fed by a header, a cookie, the `Referer` or a JSON body can be exploited against a victim is an open question. Such labels do not take it into account.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
