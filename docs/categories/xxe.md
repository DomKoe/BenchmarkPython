# XML external entities (`xxe`, CWE 611)

Suites: Flask (extended) and FastAPI.

The question is whether parsing client XML makes the server read a file the document names.

## Unsafe sinks

- `xml.sax` with external general entities switched on.
- `lxml` with `resolve_entities=True`.
- Only documents containing `SYSTEM` are refused.

## Safe sinks

- `xml.sax` with its default features.
- `xml.etree.ElementTree`.
- `lxml` with `resolve_entities=False`, `no_network=True` and `load_dtd=False`.
- A document that declares a DTD is refused before it is parsed.

## Exceptions and limits

- The attack needs upper-case `DOCTYPE` and `ENTITY`, and is lost after HTML escaping.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
