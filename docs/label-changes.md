# Label changes

`expectedresults-0.1.csv` follows the **pattern** rule and is frozen: a case is
vulnerable when an unsafe sink receives a value the client controls. From 0.3 the
extended suite follows the **exploitability** rule, which also asks whether an
attacker can deliver the attack. The rule reads the component headers
(`generator/model.py`); no case is changed by number.

## Changed in 0.3: vulnerable to safe

| Case | Source | Reason |
|---|---|---|
| 01291 | `header_flag` | The victim's own request must carry a custom header |
| 01293 | `header_flag_helper` | As above |
| 01295 | `session_flag` | The victim's session is filled from the same kind of header |
| 01299 | `header_flag_string` | As above |

These cases drop the `Secure` flag of a cookie if the request contains the header
`BenchmarkTestNNNNN: 1`. Dropping the flag only harms the person who receives the
cookie, so the attacker has to make the victim's browser send that header. A
cross-site form or link cannot set a custom header, and a cross-site script needs
the server's permission (CORS), which the application does not give. The verifier
reports these cases as not verifiable, with this reason.

01297 reads the flag from an uploaded file and stays vulnerable: a cross-site
request can send a file.

## Changed in 0.5: vulnerable to safe

| Case | Source | Reason |
|---|---|---|
| 00067 | `cookie` | Another site cannot set a cookie |
| 00068 | `cookie` | Another site cannot set a cookie |
| 00450 | `referer` | A browser percent-encodes markup in a `Referer` |
| 00451 | `referer` | A browser percent-encodes markup in a `Referer` |
| 00453 | `referer` | A browser percent-encodes markup in a `Referer` |
| 00495 | `header` | The victim's own request must carry a custom header |
| 00496 | `header` | The victim's own request must carry a custom header |
| 00515 | `referer_getlist` | A browser percent-encodes markup in a `Referer` |
| 00531 | `referer_getlist` | A browser percent-encodes markup in a `Referer` |
| 00532 | `referer_getlist` | A browser percent-encodes markup in a `Referer` |
| 00533 | `referer_getlist` | A browser percent-encodes markup in a `Referer` |
| 00596 | `header_getlist` | The victim's own request must carry a custom header |
| 00654 | `header_name` | The victim's own request must carry a custom header |
| 00655 | `header_name` | The victim's own request must carry a custom header |
| 01178 | `cookie` | Another site cannot set a cookie |
| 01271 | `session` | The session is filled from a custom header |
| 01273 | `session_unwrapped` | The session is filled from a custom header |
| 01277 | `json_body` | Another site cannot send JSON without CORS |
| 01279 | `wsgi_environ` | The victim's own request must carry a custom header |

The cross-site condition, until then applied to secure cookies only, now covers
XSS and redirects too (issue 64). The attack has to run in the victim's browser,
so another site must be able to make that browser send the value. Forms, links
and file uploads can; custom headers, cookies, a session filled from a header and
a JSON body cannot. Another site does choose part of the `Referer`, so redirects
fed by it stay vulnerable, but `<`, `>` and `"` arrive percent-encoded and none
of these cases decodes them. The verifier reports the changed cases as not
verifiable, with this reason. No case code changed.

## FastAPI suite 0.2: vulnerable to safe

| Case | Source | Reason |
|---|---|---|
| 10089 | `fastapi_header` | The victim's own request must carry a custom header |
| 10103 | `fastapi_header` | The victim's own request must carry a custom header |


## Headers corrected after attacking the safe sinks: no case changed

Safe cases are now sent a list of attacks (those that are not verifiable are
not), and Flask sinks declared safe are also attacked with nothing between them
and the client (issue 43). No attack got
through any existing case. Four sink headers claimed more than the code does, and
now say otherwise through the `exploitability:` override, so that a new case
using them is labelled correctly. `expectedresults-0.1.csv` and the labels of all
existing cases are unchanged, so no suite version moved.

| Sink | What gets through | Why the existing cases stay safe |
|---|---|---|
| `path_open_write_alt` | `../` in the file name: nothing checks it | 01008 takes its value from the request path, which the client does not choose |
| `xpath_lxml_apostrophe_check` | a JSON list such as `["' or true() or '"]`: `"'" in value` looks for an element | no case gives it a value that can be a list |
| `xpath_elementpath_apostrophe_check` | the same | the same |
| `xpath_lxml_variables` | the JSON boolean `true`, which matches every node | its cases take text only, or drop the value |

Two other findings need no header change. lxml's `XMLParser()` without arguments
resolves external parameter entities, but no safe sink uses it: the parser of
`xxe_lxml_no_entities` does not ask for them. Several safe sinks end in a server
error on a value they cannot take; each now declares the error (`raises:`). Their
cases stay safe because the error comes before any effect: at the sink's first use
of the value, when Werkzeug refuses a line break in a header
(`xss_header_value`), or, in `xxe_default_parser`, in the `except` block after
parsing has already failed. The test client cannot show what a server would do
with a split response; the refusal is the framework's.

## Headers corrected by the component review: no case changed

The review of every source, flow and sink (B5, [component-review.md](component-review.md))
tried combinations that no case has. These headers would have labelled a new case
wrongly. No existing label changed, so no suite version moved.

| Components | Correction |
|---|---|
| Ten flows that raise on, or turn into text, a list or object | `cannot_carry: [structure]`; `label` now reads it from flows as well as sources |
| `esapi_escape` | also cannot carry `/` or `:`; escaping sinks it stops declare `neutralised_by` |
| `html_escape`, `markupsafe_escape` | quoted SQL, XPath, JSON and XML sinks they stop declare `neutralised_by` |
| `append_suffix` | `nosqli_json_value` declares `neutralised_by`: no value followed by the suffix is JSON |
| `cmdi_quote_word` with `markupsafe_escape` | **safe to vulnerable**: `shlex.quote` does not quote a `Markup` value (`undone_by`) |
| `header_name` | cannot carry `:`; the `urlopen` sinks need it |
| `header_name`, `fastapi_header`, `fastapi_path` | cannot carry a line break, which `cmdi_quote_word` needs after `markupsafe_escape` |
| XXE, raw-block and brace-strip SSTI, and JSON-filter NoSQL sinks | need lower or upper case that a header name loses |
| Header-fed and session sources, `json_body` | `cross_site: false` |

A trust boundary case can no longer be labelled safe when its source's handler
writes the client value to the session; the generator stops with an error.

Some safe cases read session values that only the server sets. Their labels
assume that the session secret key is secret, although the published `app.py`
holds a constant one; see the component review.

## Reviewed and not changed

**Header names carrying a path or URL: 00610, 00612, 00613, 00615, 00618, 00619,
00620 (path traversal), 00654 and 00655 (open redirect).** It was expected that a
header name could not carry `/`. RFC 9110 does not allow it, but the server that
`runBenchmark.sh` starts accepts it. Sent over a raw connection, `../name`
reached a file outside `testfiles/`, and `//host` was returned as the redirect
location. The labels stay vulnerable and the verifier now confirms them. Limits:

- The server title-cases header names, so on a case-sensitive file system only
  files with a matching name can be reached. The verifier creates such a file.
- A proxy or server that enforces RFC 9110 would refuse these requests.
- Whether an attacker can make a victim send such a header is a separate question
  for the redirect cases. It is open, and also concerns other redirect and
  reflected XSS cases fed by headers or cookies.

**Header name into `pickle.loads`: 00657.** Header names lose their letter case,
which base64 data normally needs. Whether an attack can work around that was not
determined. The label stays vulnerable and the case stays not verifiable.
