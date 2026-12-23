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
- Another site must be able to make a victim send the value: a redirect fed by a header, a cookie, a session or a JSON body is safe. One fed by the `Referer` can be vulnerable.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
