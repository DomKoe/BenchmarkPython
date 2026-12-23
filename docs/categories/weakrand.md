# Weak randomness (`weakrand`, CWE 330)

Suites: Flask (extended) and FastAPI.

The sink alone decides: a "remember me" value is produced by one generator or another.

## Unsafe sinks

- Functions of the `random` module: `random`, `randint`, `getrandbits`, `randbytes`, `normalvariate`.
- A token is drawn with `random.choices`.

## Safe sinks

- `random.SystemRandom()` with the same functions.
- The `secrets` module: `token_bytes`, `token_hex`, `token_urlsafe`, `randbits`, `randbelow`.
- `uuid.uuid4` draws from the operating system.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
