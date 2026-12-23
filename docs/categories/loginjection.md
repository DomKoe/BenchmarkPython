# Log injection (`loginjection`, CWE 117)

Suites: Experimental (Flask).

The question is whether the client value can start a new line in the application's log.

## Unsafe sinks

- The value is concatenated into the message.
- The value is a lazy `%s` argument, which escapes nothing.
- Only line feeds are removed, so a carriage return is left.
- Only the CR LF pair is removed, so either character alone is left.

## Safe sinks

- The value is logged with `%r`.
- Carriage returns and line feeds are replaced.
- The value is encoded with `unicode_escape`.
- The value is encoded as a JSON string.

## Exceptions and limits

- A line break is a carriage return or a line feed. Other separators, such as U+2028, are not counted.
- A header cannot carry a line break as the verifier sends it.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
