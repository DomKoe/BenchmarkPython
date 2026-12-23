# Code injection (`codeinj`, CWE 94)

Suites: Flask (extended) and FastAPI.

The question is whether the client can have Python code of their choice run.

## Unsafe sinks

- The value is handed to `eval`.
- The value is handed to `exec`.
- `eval` runs the value with `__builtins__` emptied, which still evaluates any expression.

## Safe sinks

- `eval` or `exec` runs only after a check that the value is one plain string literal: it starts and ends with `'` and has no `'` in between. Anything else is refused.
- `ast.literal_eval` reads the value: literals only.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
