# Command injection (`cmdi`, CWE 78)

Suites: Flask (extended) and FastAPI.

The question is whether the client value can become part of a shell command.

## Unsafe sinks

- The value is put into the command line that a shell reads (`shell=True`, or `sh -c` with the value inside the script).
- The value is quoted with `shlex.quote`, then placed inside double quotes. The double quotes make the added single quotes ordinary characters, so `$(...)` still runs.
- A shell runs the value after a check that refuses `;` only.

## Safe sinks

- The script is a constant (`echo "$1"`) and the value is passed as a separate argument, so the shell never parses it.
- The value is quoted with `shlex.quote` and used as a word of its own.
- `echo` is started with the value as one argument and no shell.

## Exceptions and limits

- `shlex.quote` can be undone by the flow: after `markupsafe.escape`, the quotes it adds are escaped too. An attack then needs a line break in the value.
- The nested-quote sink is harmless after a flow that turns `$`, `(` and backticks into entities.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
