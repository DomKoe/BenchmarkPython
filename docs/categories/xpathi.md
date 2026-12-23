# XPath injection (`xpathi`, CWE 643)

Suites: Flask (extended) and FastAPI.

The question is whether the client value can change an XPath query over an employee file (`lxml` or `elementpath`).

## Unsafe sinks

- The value is built into the query string (f-string, concatenation, `join`, `StringIO`, compiled expression).
- Double quotes are removed from a value placed in single quotes.

## Safe sinks

- Apostrophes are replaced with `&apos;` before the value is placed between apostrophes.
- The value is passed as an XPath variable.
- A value containing an apostrophe is refused.
- The value is converted to a whole number before it enters the query.

## Exceptions and limits

- The unsafe sinks are harmless after HTML escaping, which removes the quote.
- The variable and apostrophe-check sinks hold for strings only. Under the exploitability rule they count as unsafe for a value that is not a string, such as a list or `true` from JSON. The baseline 0.1 does not ask this.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
