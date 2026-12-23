# Weak hashing (`hash`, CWE 328)

Suites: Flask (extended) and FastAPI.

The sink alone decides: the label depends on the algorithm, not on where the value comes from.

## Unsafe sinks

- MD5 (`hashlib.md5`, `hashlib.new('md5')`).
- SHA-1 (`hashlib.sha1`, `hashlib.new('sha1')`).
- `hashlib.new` takes the name from a table, and the entry used is `md5`.

## Safe sinks

- SHA-384 and SHA-512, by either call.
- `pbkdf2_hmac` with SHA-256, a random salt and many rounds.

## Exceptions and limits

- Only the algorithm is scored. A fast, unsalted hash is a poor way to store a password even with SHA-512.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
