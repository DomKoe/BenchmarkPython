# Insecure deserialization (`deserialization`, CWE 502)

Suites: Flask (extended) and FastAPI.

The question is whether decoding client data can run code.

## Unsafe sinks

- `pickle.loads` of the base64-decoded value. A pickle can call any function.
- `yaml.load` with `yaml.Loader`, which builds arbitrary Python objects from tags.
- An `Unpickler` that refuses only the modules `os`, `posix`, `nt`, `subprocess` and `sys`.

## Safe sinks

- `yaml.safe_load`, which builds plain data only. One variant returns the result unescaped; that is a cross-site scripting weakness, which this category does not score.
- An `Unpickler` whose `find_class` refuses every global.

## Exceptions and limits

- The YAML attack needs `/`, and is lost after a flow that turns `!` into an entity.
- The label of case 657 is undetermined.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
