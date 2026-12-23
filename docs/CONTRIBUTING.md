# Adding test cases

Every test case is generated. Do not edit `testcode/`, `testcode_experimental/`,
`testcode_fastapi/`,
`helpers/generated/`, the web pages, the crawler files, the OpenAPI files or the
expected results by hand: CI rejects the difference.

## How a case is built

    source  ->  flow  ->  sink          page
    where the   what       where it     web page, crawler entry
    value       happens    ends up      and OpenAPI entry
    comes from  to it

| Folder in `generator/components` | Header fields |
|---|---|
| `handlers/` | The GET handler. `stores_client_data` if it writes a client value into the session; a trust boundary case using it cannot be safe. |
| `sources/` | `controllable`: can the client choose the value? `send`: how the probe delivers it. Optional `handler`, `helper`, `cannot_carry`, `cross_site`, `encodes_markup`, `probe`. |
| `flows/` | `taint`: `preserves` or `drops`. Optional `transform` (a name or a list, such as `html-escape`), `cannot_carry`, `probe_padding`, `helper`. |
| `helpers/` | Code a source or flow names in `helper`. It is written into the case's module; with `module: <name>` it is generated once as `helpers/generated/<name>.py`, which the component imports. Names and literals that reach generated code must not hint at the label. |
| `sinks/` | `category`, `safety`: `safe` or `unsafe`. Optional `decides`, `neutralised_by`, `undone_by` (transforms that make a safe sink unsafe), `undone_probe` (probe values used then), `probe`, `error_text`, `success_text`, `rejects_all`, `needs`, `needs_cross_site`, `raises`, `attacks` (further values a safe sink's cases are sent; any that works contradicts the label; `@root` and `{case}` are filled in). |

Each file is a YAML header between `---` lines followed by the code. Placeholders
are written `{@ test @}` (test name) and `{@ value @}` (the variable that leaves
the flow). A missing placeholder value stops generation.

**Labels are never written by hand.** A case is vulnerable when the sink is
unsafe, the source is controllable, the flow preserves the value and nothing
neutralises it. A sink with `decides: sink` (hashing, randomness, the fixed
cookie flags) is vulnerable whenever it is unsafe.

## Can an attacker deliver it?

The extended manifest sets `labelling: exploitability`, which adds these header
fields to the rule. The baseline does not set it, so 0.1 never changes.

- `needs` (sink) and `cannot_carry` (source or flow): what the attack needs and
  what is lost on the way. `separator` is `/`, `colon` is `:`, `newline` is a line break, `case` is the
  letter case, `structure` is a list or object. If both name the same property,
  the case is safe.
- `needs_cross_site: true` (sink): the attack only harms the person sending the
  request. With a source marked `cross_site: false`, which another site cannot
  make a browser send, the case is safe. Every `xss` and `redirect` sink
  declares it.
- `encodes_markup: true` (source): another site chooses the value, but the
  browser percent-encodes `<`, `>` and `"` in it. With `needs_cross_site`, the
  `xss` cases are safe.
- `exploitability:` (any component): fields that replace the header's own under
  this rule only, for example `exploitability: {safety: safe}`.

A source can set its own probe values per category with `probe:`. Values the sink
sets take precedence. Record every changed label in
[label-changes.md](label-changes.md); a test compares the list.

## Checks on headers, manifests and pairings

A header or manifest entry with an unknown key or a bad value is refused; the
allowed ones are listed in `generator/validate.py`. So is a component no case
uses, unless `UNUSED` there names it with a reason. A source template assigns
`param`, unless its header says `gives: bar` (only with the flow `none`),
`gives: stream` or `flag: <expression>` (only with a sink that has
`takes_flag:`). [coverage.md](coverage.md) lists the combinations the suites
have.

## A matrix of cases

An entry of `cases` with `start` and `count` stands for every combination of the
listed sources, flows and sinks. At the end of `extended.yaml`, with `start` set
to the next free number:

    - {start: 1782, count: 4, group: xss-00, source: [form, form_getlist], flow: [assign], sink: [xss_fstring, xss_percent_format], page: email_password_form, default: bar}

`source`, `flow` and `sink` are lists, even with one name in them. Numbers are
given from `start` in list order, the source varying slowest and the sink
fastest:

| number | source       | flow   | sink               |
|--------|--------------|--------|--------------------|
| 1782   | form         | assign | xss_fstring        |
| 1783   | form         | assign | xss_percent_format |
| 1784   | form_getlist | assign | xss_fstring        |
| 1785   | form_getlist | assign | xss_percent_format |

`group`, `page`, `default`, `params` and `header` are shared, so all sinks must
be of one category and every source must suit the page. No combination is
skipped: one that cannot run is an error naming the case. So is a number used
twice, and a `count` that is not the product of the list lengths.

**Existing numbers must not change.** The only safe way to extend a matrix is to
append to the end of `source` and raise `count`; the new numbers must be free.
For a new flow or sink, add a new matrix (or single entries). Never insert,
reorder, replace or remove a name, never append to `flow` or `sink`, and never
change `start`. `count` catches a list that changed length unnoticed, but not an
edit made with a new `count`, nor a reorder: check that `git diff` after
generating changes no existing case.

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

A safe case whose flow drops the value may leave the sink with a fixed value it
always fails on. The verifier then records what the sink reads for three
different client values, and confirms the case if the text is the same each time
and free of the attack. It stays `not verifiable` if that cannot be observed.

This only looks at the variable handed to the sink. So the sink's code must read
it as `{@ value @}` and must not name `param`, `bar`, `request` or `session`
anywhere else, not even in a string or a comment. Otherwise the verifier does not
confirm the case this way.

## Attacks on safe cases

A safe case that can be verified is sent the `attacks` and `shapes` of its category in
`generator/categories.yaml`, and its sink's `attacks`. When you add one:

- An attack must work against some unsafe sink of the category, or `verify/run.sh`
  fails. If none has the weakness it aims at, add a small one to
  `verify/witnesses/sinks/`. A value that is only an odd shape goes in `shapes`.
- It must not contain the text that shows success, where the sink could repeat
  its input. Payloads must be harmless: an echo, a marker file, a listener on
  loopback.
- Give it a form that survives the flows: without spaces for
  `split_first_word`, for example.
- A safe case must receive at least six different values, or be listed with a
  reason under `fewer_than_six_variants` in `verify/expected.yaml`.
- Deserialization sinks name what they read (`kind: pickle` or `kind: yaml`),
  and each needs six attacks that work on that kind.
- A sink observed another way than its category (`probe: {check: ...}`) uses the
  list under `attacks_by_check`.

A sink declared `safe` must hold when the value is handed straight to it. If an
attack ends in a server error there, and that error is a refusal before any
effect, declare a part of it: `raises: ["no attribute 'startswith'"]`. Keep it
specific; a broad entry hides a success.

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

       - {number: 1782, group: sqli-00, source: form, flow: assign, sink: sqli_executescript, page: email_password_form, default: bar}

3. Generate, test and verify:

       pip install -r requirements-dev.txt
       python -m generator.generate
       verify/test.sh       # all tests; needs Docker
       verify/run.sh        # needs Docker

   Plain `pytest` skips the tests that would execute a vulnerable handler on
   your machine. `verify/test.sh` runs them all in a container without network
   access. Set `BENCHMARK_RUN_VULNERABLE=1` only on a machine you throw away
   afterwards, as CI does.

   `verify/run.sh` probes twice: through the frameworks' test clients, and then
   with the apps served on loopback inside the container (`probe.py --http`). A
   case that differs between the two fails the run unless `verify/expected.yaml`
   lists it under `http:` as `{differs: [fields], reason: ...}`. Fix the verifier
   instead if its model of the test client is wrong.

4. `verify/run.sh` must report your case as `confirmed`. Its report is
   `verify/out/verification.json`. If the category's standard probe does not fit
   your sink, set `probe:` in the sink header; `generator/categories.yaml` shows
   the fields.

5. Update the results document, which CI compares with the committed one:

       python -m verify.report verify/out/verification.json

   `verify/run.sh` fails if the cases that are not verifiable, or not reached by
   the crawler, differ from those in `verify/expected.yaml`. If your change
   means to move a case into or out of either set, edit that file and give the
   reason.

Add at least one vulnerable and one safe case for each new component.

If the change alters what is safe in a category, update its page in
[categories](categories). A new category needs a page there and a row in the
category table of [README.md](../README.md); a test checks the pages.

## The experimental suite

`ssrf`, `ssti` and `nosqli` cases live in `generator/manifests/experimental.yaml`,
numbered from 5001, and never in the main manifests: the scorer stops on a
category it does not know. `python -m generator.generate` writes every suite.
Give a suite's release a `suite:` name to get its own directory and files.

- A sink with `needs: [structure]` is exploitable only if the client can send an
  object. Sources that always give a string say `cannot_carry: [structure]`.
- One failing probe does not show that a case is safe. The verifier sends every
  safe case the category's `attacks` list, plus any `attacks` of the sink. When
  you add a safe sink, add the payloads you would try against it.
- `@service`, `@target` and `@tport` in a probe or attack stand for the loopback
  listeners of the SSRF cases.
- `verify/expected.yaml` has a section of its own for this suite.

## The FastAPI suite

Its cases live in `generator/manifests/fastapi.yaml`, numbered from 10001. The
release says `framework: fastapi`, which selects
`templates/module-fastapi.py.j2`. Use only categories the scorer knows.

- Sources say `framework: fastapi` too, and what the handler declares:
  `signature` (parameters), `asynchronous` (`async def`) and `route_suffix`.
  Every source binds `param`.
- Flows and sinks are shared with Flask where they use no Flask API; otherwise
  add a `fastapi_` sink, with safe and unsafe cases.
- `async_await` and `async_gather_other` call `asyncio.run`, which fails inside
  an `async def` handler.
- A source that validates its value (`int`, a pattern) is `controllable: false`
  only for the categories it lists in `only_categories`.
- `cross_site: false` marks what another site cannot make a browser send.
  `Body` parameters need a JSON content type; `await request.json()` does not.
- A source must not use a name that a sink assigns, such as `dict` or `input`:
  Python then treats it as local in the whole handler.
- `verify/asgi.py` runs the handlers for the verifier and raises for values a
  server would not deliver. `verify/expected.yaml` has a section for the suite.

## Limits

- The BenchmarkUtils crawler sends form, query, cookie and header parameters,
  and JSON bodies for entries of type `SPRINGWS`. JSON cases are therefore sent.
  `verify/crawl.sh` runs the real crawler to check this
  ([crawler-results.md](crawler-results.md)); run it after changing how crawler
  entries are generated. In a JSON body the crawler escapes only `"`, so the crawler
  file stores backslashes, line breaks and tabs already JSON-escaped. A tool
  that puts its own value in that place has to escape them the same way.
- It cannot send file uploads, so upload cases are reached only through their
  web page or `openapi.yaml`. Tracked in
  [issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28).
- The bundled server title-cases HTTP header names and does not accept `:` or `_`
  in them. It does accept `/`, which RFC 9110 does not allow, and the crawler
  sends it. Cases that read a
  header *name* cannot all be verified.
