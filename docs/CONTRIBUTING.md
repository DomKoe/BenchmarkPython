# Adding test cases

Every test case is generated. Do not edit `testcode/`, the web pages, the crawler
file, `openapi.yaml` or the expected results by hand: CI rejects the difference.

## How a case is built

    source  ->  flow  ->  sink          page
    where the   what       where it     web page, crawler entry
    value       happens    ends up      and OpenAPI entry
    comes from  to it

| Folder in `generator/components` | Header fields |
|---|---|
| `sources/` | `controllable`: can the client choose the value? `send`: how the probe delivers it. Optional `handler`, `helper`. |
| `flows/` | `taint`: `preserves` or `drops`. Optional `transform` (`html-escape`), `probe_padding`. |
| `sinks/` | `category`, `safety`: `safe` or `unsafe`. Optional `decides`, `neutralised_by`, `probe`, `error_text`, `success_text`, `rejects_all`. |

Each file is a YAML header between `---` lines followed by the code. Placeholders
are written `{@ test @}` (test name) and `{@ value @}` (the variable that leaves
the flow). A missing placeholder value stops generation.

**Labels are never written by hand.** A case is vulnerable when the sink is
unsafe, the source is controllable, the flow preserves the value and nothing
neutralises it. A sink with `decides: sink` (hashing, randomness, the fixed
cookie flags) is vulnerable whenever it is unsafe.

## Error branches

A safe case only counts as confirmed if the sink accepts a harmless value. These
sink header fields tell the verifier what a refusal looks like:

- `error_text`: the text, or list of texts, the sink answers when it fails or
  refuses its input. Required for every sink with an `except`; also list guards
  that return early. Copy a part of the message that appears literally in the
  sink's code. A normal negative answer, such as "nothing found", is not an error.
- `success_text`: text the sink answers only when it succeeds. Required if an
  error branch answers nothing, so that there is no error text to look for.
- `rejects_all: true`: the sink refuses every input, valid ones included.
  `error_text` is then the refusal the verifier must see for the harmless value.

The harmless value is `benign` in `generator/categories.yaml`. If your sink does
not accept it, set another one in the sink header:

    {category: deserialization, safety: safe, probe: {benign: 'text: hello'}, error_text: "There was an error"}

The probe payload must also survive the flows your sink is used with. If a flow
splits the value at a space or escapes quotes, choose a payload without them.
Otherwise the probe fails because of the flow and says nothing about the sink.

A safe case whose flow drops the value can still be `not verifiable`: the sink
then gets the flow's fixed value, and may always fail on it.

## Example: add a SQL injection sink

1. Create `generator/components/sinks/sqli_executescript.py.j2`. Indent the code
   with two tabs.

       ---
       {category: sqli, safety: unsafe}
       ---
       		import helpers.db_sqlite

       		con = helpers.db_sqlite.get_connection()
       		cur = con.cursor()
       		cur.execute('SELECT username from USERS where password = \'' + {@ value @} + '\'')
       		RESPONSE += (
       			helpers.db_sqlite.results(cur, 'password lookup')
       		)
       		con.close()

       		return RESPONSE

2. Add a case at the end of `generator/manifests/extended.yaml`, using the next
   free number:

       - {number: 1301, group: sqli-00, source: form, flow: assign, sink: sqli_executescript, page: email_password_form, default: bar}

3. Generate, test and verify:

       pip install -r requirements-dev.txt
       python -m generator.generate
       pytest
       verify/run.sh        # needs Docker

4. `verify/run.sh` must report your case as `confirmed`. Its report is
   `verify/out/verification.json`. If the category's standard probe does not fit
   your sink, set `probe:` in the sink header; `generator/categories.yaml` shows
   the fields.

Add at least one vulnerable and one safe case for each new component.

## Limits

- The BenchmarkUtils crawler sends form, query, cookie and header parameters,
  and JSON bodies for entries of type `SPRINGWS`. JSON cases are therefore sent;
  this is checked with the verifier's model of the crawler, not yet by running
  the real crawler. In a JSON body the crawler escapes only `"`, so the crawler
  file stores backslashes, line breaks and tabs already JSON-escaped. A tool
  that puts its own value in that place has to escape them the same way.
- It cannot send file uploads, so upload cases are reached only through their
  web page or `openapi.yaml`. Tracked in
  [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28).
- HTTP header names cannot carry characters such as `/` or `:`, and their letter
  case is not preserved. Cases that read a header *name* cannot all be verified.
