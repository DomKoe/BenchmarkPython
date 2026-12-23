# Server-side template injection (`ssti`, CWE 1336)

Suites: Experimental (Flask).

The question is whether the client value is compiled as part of a Jinja template.

## Unsafe sinks

- The value is the template, or is concatenated or formatted into it. Autoescaping does not help.
- The value is wrapped in `{% raw %}`, which the value can close.
- `{{` and `}}` are removed, but `{% ... %}` is left.
- Only values containing `{{` are refused before rendering.

## Safe sinks

- The value is passed to a fixed template as a variable.
- The value is escaped and substituted with `string.Template`.
- A value containing `{`, or that is not a string, is refused.
- The value is escaped and formatted into a fixed string; no template engine reads it.

## Exceptions and limits

- The unsafe sinks can be harmless after a flow that turns braces into entities.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
