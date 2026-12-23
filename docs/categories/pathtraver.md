# Path traversal (`pathtraver`, CWE 22)

Suites: Flask (extended) and FastAPI.

The question is whether the client value can name a file outside the `testfiles` directory. Reading, writing and testing whether a file exists all count.

## Unsafe sinks

- The value is appended to the directory name and the path is opened or tested: `open`, `codecs.open`, a `file:` URI, `os.path.exists`.
- The value is joined with `pathlib` and read or tested without resolving the result.
- One write sink (`path_open_write_alt`) checks nothing. The baseline 0.1 counts it as safe; the later rule does not.
- `../` is removed once, in one pass, from the value.

## Safe sinks

- A value containing `../` is refused before the path is used.
- The path is resolved and must start with the resolved directory followed by a separator.
- The resolved path is compared with the unresolved directory name. Nothing ever matches, so every input is refused: safe, though also useless.
- Only the last part of the path is kept (`os.path.basename`).

## Exceptions and limits

- Every attack here needs `/`. If the source or the flow cannot carry one, the case is safe.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
