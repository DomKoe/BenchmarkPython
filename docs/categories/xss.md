# Cross-site scripting (`xss`, CWE 79)

Suites: Flask (extended) and FastAPI.

The question is whether the client value reaches an HTML response as markup.

## Unsafe sinks

- The value is put into the response body by concatenation, an f-string, `%`, or `str.format`.
- `html.escape` is applied to a value in an unquoted attribute.

## Safe sinks

- The value is put into a response header, not into the body.
- The value is passed to a template that escapes it.

## Exceptions and limits

- A flow that HTML-escapes the value first makes the unsafe sinks safe.
- FastAPI sources that only accept an integer, or letters, cannot deliver markup.
- Another site must be able to make a victim send the value: a case fed by a header, a cookie, a session or a JSON body is safe. So is one fed by the `Referer`, in which a browser percent-encodes markup.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
