# NoSQL injection (`nosqli`, CWE 943)

Suites: Experimental (Flask).

The question is whether the client value can change a MongoDB query. The database is `mongomock`, so operator behaviour is shown for `mongomock` only.

## Unsafe sinks

- The value is the query value, so an object such as `{"$ne": null}` becomes an operator.
- The same, after a check that refuses only strings containing `$`.
- The value is concatenated into JSON text that is then parsed.
- The value is itself parsed as JSON.
- The value is used as a regular expression.
- The value is used as a regular expression after `^`.

## Safe sinks

- `$eq` with the value.
- The value is converted with `str`.
- A value that is not a string is refused.
- The value is escaped with `re.escape` and anchored.
- The value is turned into a string inside an `$in` list.

## Exceptions and limits

- The first two sinks need a source that can send an object; with one that gives only strings the case is safe.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
