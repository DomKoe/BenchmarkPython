# Trust boundary violation (`trustbound`, CWE 501)

Suites: Flask (extended) only.

The question is whether a value from the client is stored in the session, where later code would trust it.

## Unsafe sinks

- The value is stored as a session value, under a fixed key or in a list.
- The value is used as a session key.
- The value is HTML-escaped and then stored. Escaping does not make it trustworthy.
- `session.update` stores the value inside a dictionary.

## Safe sinks

- The value is kept in `flask.g`, which lasts only for the request.
- The value only selects from a fixed table; the stored value is from the table.
- The value is stored only if it is one of two fixed words.

## Exceptions and limits

- A case whose handler already writes a client value into the session is never built with a safe sink of this category.
- Labels assume a client cannot forge a session. `app.py` makes a new `app.secret_key` at every start.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
