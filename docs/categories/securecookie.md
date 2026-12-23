# Insecure cookie (`securecookie`, CWE 614)

Suites: Flask (extended) and FastAPI.

The question is whether a cookie is set without the `Secure` flag. Judge by the cookie that is set, not by the response text: the sinks with a fixed `secure=True` also say the flag is false.

## Unsafe sinks

- `secure=False`, written in the code. The sink alone decides.
- The flag, or the whole `Set-Cookie` string, is computed from the request. Here the source and flow decide.
- `set_cookie` is called without `secure`, which leaves the flag out.

## Safe sinks

- `secure=True`, written in the code.
- The header is built with `http.cookies` and has `Secure` set.

## Exceptions and limits

- A computed flag only hurts whoever receives the cookie, so an attacker has to make the victim's request switch it off. A custom header, or a session value filled from one, cannot be set by another site: such cases are safe. An uploaded file can be sent cross-site, so those stay vulnerable. See [label changes](../label-changes.md).

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
