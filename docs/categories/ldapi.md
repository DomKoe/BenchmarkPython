# LDAP injection (`ldapi`, CWE 90)

Suites: Flask (extended) and FastAPI.

The question is whether the client value can change the meaning of a search filter.

## Unsafe sinks

- The value is placed into a filter as it is, in a single condition or in a compound one.
- The value is escaped with `escape_rdn`, which is meant for distinguished names and does not protect a filter.
- Only parentheses are escaped before the value joins the filter.

## Safe sinks

- The value is escaped with `escape_filter_chars`.
- The value must be a string matching `[A-Za-z0-9 ]+`; anything else is refused.
- Every byte of the value is written as an LDAP escape.

## Exceptions and limits

- The unsafe sinks are harmless after a flow that turns `*` and parentheses into entities.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
