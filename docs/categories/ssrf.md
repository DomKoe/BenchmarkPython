# Server-side request forgery (`ssrf`, CWE 918)

Suites: Experimental (Flask).

The question is whether the client can make the server connect somewhere it should not. The permitted destination is a backend on loopback.

## Unsafe sinks

- The value is the URL.
- The value is the host of a URL or of an `http.client` connection.
- The URL only has to contain the permitted host and port somewhere.
- A deny list refuses the text `127.0.0.1` and `localhost`; other spellings of the same address pass.
- Only the host name is checked, so every local port is allowed.

## Safe sinks

- The value must be one of a fixed list of URLs, or a key of a fixed table.
- The value is percent-encoded into the query of a fixed URL.
- The URL is parsed, its scheme, host and path are checked, and a new URL is built from the fixed base.
- The address is fixed and the value travels only as a request header.

## Exceptions and limits

- The URL attacks need a colon; if it cannot be carried, the case is safe.
- The safe sinks request without following redirects or using a proxy (`helpers/outbound.py`).

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
