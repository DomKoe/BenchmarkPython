# SQL injection (`sqli`, CWE 89)

Suites: Flask (extended) and FastAPI.

The question is whether the client value can change the structure of an SQL statement (SQLite).

## Unsafe sinks

- The value is formatted into a quoted string.
- Quotes are doubled, but the value is used as a number with no quotes around it.
- Quotes are escaped with a backslash, which SQLite does not treat as an escape.

## Safe sinks

- A query parameter (`?`).
- The value is converted with `int` first.
- The value only selects a column name from a fixed table.
- Quotes are doubled and the value stays inside a quoted literal.
- An `IN (?, ...)` list is built with one placeholder per value, and the values are bound.

## Exceptions and limits

- The quoted-string sink is harmless after HTML escaping, which removes the quote.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
