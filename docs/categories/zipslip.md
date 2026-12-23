# Archive path traversal (`zipslip`, CWE 22)

Suites: Experimental (Flask).

The question is whether the name of an archive entry, taken from the client value, can write a file outside the target directory.

## Unsafe sinks

- The entry name is joined to the directory.
- The joined path is checked with `startswith` without normalising it.
- `../` is removed once.
- Only the start of the name is checked.

## Safe sinks

- The entry is extracted with `ZipFile.extract`.
- The resolved path must stay below the directory.
- Only the last component of the name is used.
- Names with a `..` component or a leading slash are refused.

## Exceptions and limits

- The case builds the archive itself; only the entry name comes from the client.
- The sinks create new files only and do not overwrite existing ones.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
