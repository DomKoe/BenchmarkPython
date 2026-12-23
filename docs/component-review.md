# Component review

One verdict for every source, flow and sink component (backlog item B5). The
question for each header: is it true in every case that uses the component, and
in any case that could use it? Labels follow `generator/model.py`.

## Method

- Headers and code were read.
- The scripts that ran the pairs and the container checks were scratch files.
  They are not committed, so those results cannot be rerun from the repository.
- Every case that exists is already probed by `verify/run.sh`, so the new ground
  is combinations that no case has. In a container without network access, each
  flow was paired with each unsafe or safe Flask sink that the flow decides
  (value from a form field and from a JSON body), and each client-controlled
  source with those sinks through `assign` or `none`; each pair was sent the
  case probe and the category's attack list ("pairs" below). Pairs, not triples:
  an effect that needs a particular source, flow and sink together is not
  covered. A pair that no listed value exploits is not thereby safe, so a header
  was changed only where there is also a reason. Hits on three path existence
  sinks after `esapi_escape` were files an earlier write had left behind; run
  alone they fail.
- Flows that keep the value were run on lists, objects and booleans, and on text
  with `/` and `:` (`tests/test_component_review.py`).

Verdicts: **holds**; **holds, with limits** (true as used, with a condition the
header does not state); **corrected** (the header claimed more or less than the
code does); **not reviewed: excluded** (only concerns case 00657, which is not
analysed).

**No label of an existing case changed.** Corrections to sinks are under their
`exploitability:` key or in keys that only that rule reads, so
`expectedresults-0.1.csv` is untouched.

A verdict is about the case's own category. A weakness of another kind in the
same handler (unescaped output, for example) is not scored.

## Sources

| Component | Header claims | Verdict | Evidence |
|---|---|---|---|
| `args` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `args_getlist` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `constant_value` | controllable: false, cannot_carry: [structure] | holds | `get_safe_value` returns `bar` whatever is sent. |
| `cookie` | controllable: true, handler: set_cookie, cannot_carry: [structure], cross_site: false | holds, with limits | Delivers its text unchanged to every unsafe sink tried (pairs). `cross_site: false`: another site cannot set a cookie in the victim's browser. |
| `fastapi_body_any` | controllable: true, cross_site: false | holds | Fed to every FastAPI sink it is paired with in the pairwise run. FastAPI 0.136 does not parse a body without a JSON content type (checked), so `cross_site: false` holds. |
| `fastapi_body_field` | controllable: true, cannot_carry: [structure], cross_site: false | holds | Fed to every FastAPI sink it is paired with in the pairwise run. FastAPI 0.136 does not parse a body without a JSON content type (checked), so `cross_site: false` holds. |
| `fastapi_cookie` | controllable: true, handler: set_cookie, cannot_carry: [structure], cross_site: false | holds, with limits | Fed to every FastAPI sink it is paired with in the pairwise run. `cross_site: false`, as for the Flask `cookie` source. |
| `fastapi_form` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `fastapi_form_list` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `fastapi_header` | controllable: true, cannot_carry: [newline, structure], cross_site: false | corrected | Fed to every FastAPI sink it is paired with in the pairwise run. A custom header: `cross_site: false`. uvicorn turns a folded line into a space (shown in the container): added `newline` to `cannot_carry`. |
| `fastapi_int_query` | controllable: false, cannot_carry: [structure], only_categories: [sqli, cmdi, xss, xpathi, ldapi, redirect] | holds, with limits | `controllable: false` holds because of the validation, and only for the categories in `only_categories` (digits or letters can still be an attack elsewhere); a test enforces the key. |
| `fastapi_path` | controllable: true, cannot_carry: [newline, structure] | corrected | Fed to every FastAPI sink it is paired with in the pairwise run. Text only, and no `{item:path}` route receives a line break: added `newline` to `cannot_carry`. |
| `fastapi_pattern_form` | controllable: false, cannot_carry: [structure], only_categories: [sqli, cmdi, xss, xpathi, ldapi, redirect] | holds, with limits | `controllable: false` holds because of the validation, and only for the categories in `only_categories` (digits or letters can still be an attack elsewhere); a test enforces the key. |
| `fastapi_query` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `fastapi_query_list` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `fastapi_query_params` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `fastapi_request_json` | controllable: true | holds, with limits | Fed to every FastAPI sink it is paired with in the pairwise run. `request.json()` ignores the content type (checked), so another site can send it: `cross_site` is rightly true, unlike the `Body` sources. Its handler is `async`, so a flow that calls `asyncio.run` fails in it (see B6 below). |
| `fastapi_upload` | controllable: true, cannot_carry: [structure] | holds | Fed to every FastAPI sink it is paired with in the pairwise run. Text only; unsafe sinks that run under FastAPI receive it unchanged. |
| `form` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `form_getlist` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `form_key_name` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `header` | controllable: true, cannot_carry: [structure], cross_site: false | corrected | Added `cross_site: false`: a custom header needs a CORS preflight. Delivers its text unchanged to every unsafe sink tried (pairs). A request can put a line break in it with a folded header line ending in a bare LF: werkzeug removes CR LF only (shown in the container; `cmdi_quote_word` after `markupsafe_escape` runs the command). The verifier does not send folded lines, and characters beyond latin-1 do not arrive. |
| `header_flag` | controllable: true, cannot_carry: [structure], cross_site: false | holds | Only the victim's own request can carry the header: `cross_site: false`. Meant for the cookie sinks that read the variable they set. |
| `header_flag_discarded` | controllable: false, cannot_carry: [structure], cross_site: false | holds | The header is read and dropped; the variable is a constant. |
| `header_flag_helper` | controllable: true, helper: should_be_secure, cannot_carry: [structure], cross_site: false | holds | Only the victim's own request can carry the header: `cross_site: false`. Meant for the cookie sinks that read the variable they set. |
| `header_flag_helper_discarded` | controllable: false, helper: should_be_secure, cannot_carry: [structure], cross_site: false | holds | The header is read and dropped; the variable is a constant. |
| `header_flag_string` | controllable: true, cannot_carry: [structure], cross_site: false | holds | Only the victim's own request can carry the header: `cross_site: false`. Meant for the cookie sinks that read the variable they set. |
| `header_flag_string_discarded` | controllable: false, cannot_carry: [structure], cross_site: false | holds | The header is read and dropped; the variable is a constant. |
| `header_getlist` | controllable: true, cannot_carry: [structure], cross_site: false | corrected | Added `cross_site: false`: a custom header needs a CORS preflight. Delivers its text unchanged to every unsafe sink tried (pairs). A request can put a line break in it with a folded header line ending in a bare LF: werkzeug removes CR LF only (shown in the container; `cmdi_quote_word` after `markupsafe_escape` runs the command). The verifier does not send folded lines, and characters beyond latin-1 do not arrive. |
| `header_name` | controllable: true, cannot_carry: [case, colon, newline, structure], cross_site: false | corrected | Added `cross_site: false`, and `colon` and `newline` to `cannot_carry`: werkzeug ends a name at ':', drops one with '_', title-cases the rest and takes no folded name; a space is not accepted, `/` is. Sinks that need a colon, a line break or lower case now say so. Combinations where no attack was found but none is ruled out are listed below. Its pairing with `deser_pickle_loads` is not reviewed: excluded. |
| `json_body` | controllable: true, cross_site: false | corrected | Carries lists and objects. `get_json` returns nothing unless the content type is JSON (checked), so `cross_site: false`; `json_body` lacked it and has it now. XSS and redirects fed by it are part of the open question. |
| `json_body_discarded` | controllable: false, cross_site: false | corrected | The value is read and dropped; `bar` is a constant. Added `cross_site: false`. |
| `json_body_param` | controllable: true, cross_site: false | holds, with limits | Carries lists and objects. `get_json` returns nothing unless the content type is JSON (checked), so `cross_site: false`; `json_body` lacked it and has it now. XSS and redirects fed by it are part of the open question. |
| `path_segment` | controllable: false, cannot_carry: [structure] | holds | The route is fixed, so the segment is always `benchmark`. |
| `query_string` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `raw_stream` | controllable: true, cannot_carry: [structure] | holds, with limits | Hands on a stream object, not text. It works only with the `direct` flow and sinks that read a stream (hash, cookie), which is how cases 01194 and 01195 use it. The build refuses other pairings (see B6 below). |
| `referer` | controllable: true, cannot_carry: [structure], encodes_markup: true | holds, with limits | Delivers its text unchanged to every unsafe sink tried (pairs). Another site chooses its referrer policy and part of the URL, so a redirect works and markup arrives percent-encoded: `encodes_markup`. |
| `referer_getlist` | controllable: true, cannot_carry: [structure], encodes_markup: true | holds, with limits | Delivers its text unchanged to every unsafe sink tried (pairs). Another site chooses its referrer policy and part of the URL, so a redirect works and markup arrives percent-encoded: `encodes_markup`. |
| `session` | controllable: true, handler: session_value_input, cannot_carry: [structure], cross_site: false | corrected | The GET handler copies a header into the session. Added `cross_site: false`. Text only while the secret key is secret (see below). The handler writes the header into the session, so a safe trust boundary case cannot use it; the generator refuses that. |
| `session_discarded_other_key` | controllable: false, handler: session_tainted_input_safe_constant, cannot_carry: [structure], cross_site: false | corrected | The sink gets another session key, which the server sets to a constant. Added `cross_site: false`. Holds only while the secret key is secret (see below). The handler still writes the header into the session, so it is refused with a safe trust boundary sink. |
| `session_flag` | controllable: true, handler: session_flag_input, cannot_carry: [structure], cross_site: false | holds, with limits | As `header_flag`, through the session; holds while the secret key is secret. |
| `session_flag_discarded_read` | controllable: false, handler: session_flag_constant, cannot_carry: [structure], cross_site: false | holds, with limits | The flag key is set to a constant. Holds only while the secret key is secret (see below). |
| `session_param` | controllable: true, handler: session_value_input, cannot_carry: [structure], cross_site: false | holds, with limits | The GET handler copies a header into the session. `cross_site: false` was already declared. Text only while the secret key is secret (see below). The handler writes the header into the session, so a safe trust boundary case cannot use it; the generator refuses that. |
| `session_unwrapped` | controllable: true, handler: session_value_input, helper: unwrap, cannot_carry: [structure], cross_site: false | corrected | The GET handler copies a header into the session. Added `cross_site: false`; the `unwrap` helper returns what it gets. Text only while the secret key is secret (see below). The handler writes the header into the session, so a safe trust boundary case cannot use it; the generator refuses that. |
| `session_unwrapped_discarded_stored` | controllable: false, handler: session_value_constant, helper: unwrap, cannot_carry: [structure], cross_site: false | corrected | The server sets the session key to a constant and no client value is stored. Added `cross_site: false`. Holds only while the secret key is secret (see below). |
| `upload` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `upload_discarded` | controllable: false, cannot_carry: [structure] | holds | The value is read and dropped; `bar` is a constant. |
| `upload_flag` | controllable: true, cannot_carry: [structure] | holds | A cross-site form can send a file, so `cross_site` stays true; case 01297 is confirmed. |
| `upload_flag_discarded` | controllable: false, cannot_carry: [structure] | holds | The file is read and dropped; `secure` is a constant. |
| `upload_param` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `wrapper_form` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `wrapper_query` | controllable: true, cannot_carry: [structure] | holds | Delivers its text unchanged to every unsafe sink tried (pairs). Text only: the frameworks give strings here. |
| `wsgi_environ` | controllable: true, cannot_carry: [structure], cross_site: false | corrected | The environment key is a request header. `wsgi_environ` lacked `cross_site: false` and has it now. Delivers its text unchanged to every unsafe sink tried (pairs). |
| `wsgi_environ_discarded` | controllable: false, cannot_carry: [structure], cross_site: false | corrected | The value is read and dropped; `bar` is a constant. Added `cross_site: false`. |
| `wsgi_environ_param` | controllable: true, cannot_carry: [structure], cross_site: false | holds, with limits | The environment key is a request header. `wsgi_environ` lacked `cross_site: false` and has it now. Delivers its text unchanged to every unsafe sink tried (pairs). |
| `values_get` | controllable: true, cannot_carry: [structure] | holds | `request.values` holds the query and the form; the case posts a form. |
| `form_items_loop` | controllable: true, cannot_carry: [structure] | holds | A loop over the form fields finds the field. |
| `form_body_parsed` | controllable: true, cannot_carry: [structure] | holds | The raw body is read and parsed by hand. |
| `args_dict` | controllable: true, cannot_carry: [structure] | holds | The query as a dictionary. |
| `url_query_parsed` | controllable: true, cannot_carry: [structure] | holds | The query is taken from the URL and parsed. |
| `header_items_loop` | controllable: true, cannot_carry: [structure], cross_site: false | holds | A loop over the headers, matching the name without case. |

## Flows

| Component | Header claims | Verdict | Evidence |
|---|---|---|---|
| `always_true_condition` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `append_suffix` | taint: preserves, transform: suffix, cannot_carry: [structure] | corrected | Raises on anything but text: added `cannot_carry: [structure]` and `transform: suffix`. With the suffix no value is valid JSON. Other sinks may be hard or impossible to attack through it (below). |
| `assign` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `async_await` | taint: preserves, helper: async_await | holds | Returns the same object for lists, objects and booleans (test). |
| `async_gather_other` | taint: drops, helper: async_gather_other | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `base64_round_trip` | taint: preserves, cannot_carry: [structure] | corrected | Raises on a list or object: added `cannot_carry: [structure]` (test). |
| `class_field` | taint: preserves, helper: class_field | holds | Returns the same object for lists, objects and booleans (test). |
| `class_other_field` | taint: drops, helper: class_other_field | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `config_read_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `config_read_tainted` | taint: preserves, cannot_carry: [structure] | corrected | Raises on non-text: added `cannot_carry: [structure]`. A '%' must be written '%%'; the SSTI attacks work written so. |
| `copy_before_append` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `copy_before_append_value` | taint: drops | holds | As `copy_before_append`, with a constant given by the manifest. |
| `dict_overwritten_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `dict_read_tainted` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `direct` | taint: preserves | holds, with limits | Hands `param` to the sink. Only for sources that assign `param` (B6 below). |
| `esapi_escape` | taint: preserves, transform: [html-escape, entity-escape], cannot_carry: [separator, colon, newline, structure] | corrected | Only letters, digits, space and `,.-_` survive; a list is joined, an object raises: added `cannot_carry: [separator, colon, newline, structure]` and the transform `entity-escape`. The entities contain '&', '#' and ';', which still inject into an unquoted shell command. |
| `function_constant` | taint: drops, helper: function_constant | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `function_constant_value` | taint: drops, helper: function_constant_value | holds | As `function_constant`, with a constant given by the manifest. |
| `function_relay` | taint: preserves, helper: function_relay | holds | Returns the same object for lists, objects and booleans (test). |
| `html_escape` | taint: preserves, transform: html-escape, cannot_carry: [structure] | corrected | Raises on non-text: added `cannot_carry: [structure]`. Leaves no quote or '<', so quoted SQL, XPath and JSON and XML sinks now declare `neutralised_by`. |
| `if_constant_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `if_constant_safe_value` | taint: drops | holds | As `if_constant_safe`, with a constant given by the manifest. |
| `list_pop_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `list_pop_tainted` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `markupsafe_escape` | taint: preserves, transform: [html-escape, markup], cannot_carry: [structure] | corrected | Turns anything into `Markup` text: added `cannot_carry: [structure]` and the transform `markup`, which undoes `shlex.quote` (`cmdi_quote_word`). |
| `match_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `match_tainted` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `module_constant` | taint: drops, helper: module_constant | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `module_relay` | taint: preserves, helper: module_relay | holds | Returns the same object for lists, objects and booleans (test). |
| `none` | taint: preserves | holds, with limits | Keeps the value a source assigned to `bar`. Only for such sources (B6 below). |
| `not_in_condition` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `slice_concatenation` | taint: preserves, cannot_carry: [structure] | corrected | Raises on a list or object: added `cannot_carry: [structure]` (test). |
| `split_first_word` | taint: preserves, cannot_carry: [structure] | corrected | Raises on a list or object: added `cannot_carry: [structure]` (test). |
| `superstring_slice` | taint: preserves, cannot_carry: [structure] | corrected | Turns a list or object into its text, less the last character: added `cannot_carry: [structure]`. |
| `ternary_constant_safe` | taint: drops | holds | The sink gets a constant. No safe-labelled pair with any flow was exploited through it (pairs); the boundary flows are also tested with many values. |
| `ternary_constant_tainted` | taint: preserves | holds | Returns the same object for lists, objects and booleans (test). |
| `thing_factory` | taint: preserves, cannot_carry: [structure] | corrected | Configured to build `Thing2`, which adds the value to a string and so raises on a list or object: added `cannot_carry: [structure]` (test). |
| `closure_discard` | taint: drops | holds | The closure captures the value and returns the other one. |
| `closure_relay` | taint: preserves | holds | A closure returns the captured value. |
| `comprehension_discard` | taint: drops | holds | A comprehension filters for the other entry. |
| `comprehension_relay` | taint: preserves | holds | A comprehension filters for the entry that holds the value. |
| `context_manager_relay` | taint: preserves | holds | A context manager that yields what it was given. |
| `decorator_relay` | taint: preserves | holds | A decorator that only forwards its arguments. |
| `generator_discard` | taint: drops | holds | The generator stops before the value is produced. |
| `generator_relay` | taint: preserves | holds | The second value of a generator is read. |
| `hex_round_trip` | taint: preserves, cannot_carry: [structure] | holds | Hex encoding and back; an object has no `encode`. |
| `queue_discard` | taint: drops | holds | Only the first value is taken from the queue. |
| `queue_relay` | taint: preserves | holds | The second value taken from a queue. |

## Sinks

| Component | Header claims | Verdict | Evidence |
|---|---|---|---|
| `cmdi_arg_list` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Also injectable after `esapi_escape`: the entities hold shell operators. |
| `cmdi_positional` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `cmdi_quote_nested` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping: added `neutralised_by`. |
| `cmdi_quote_word` | safety: safe, exploitability: {undone_by: [markup], needs: [newline]} | corrected | Safe for text, not for `Markup`: `shlex.quote` returns its own quotes escaped there, and a value with a line break runs a second command. Added `undone_by: [markup]` and `needs: [newline]`, with a payload used only when a flow undoes the sink. Confirmed in the container from a form field and from a folded header. |
| `cmdi_shell_string` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Also injectable after `esapi_escape`: the entities hold shell operators. |
| `cmdi_argv_no_shell` | safety: safe | holds | No shell is started. With the shell put back, an attack works. |
| `cmdi_semicolon_denylist` | safety: unsafe | holds | Command substitution gets past the check. A value with `;` is refused. |
| `codeinj_eval` | safety: unsafe | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). After `esapi_escape` no brackets or quotes remain, yet a plain expression is still evaluated and `import` still runs, so less can be done but the input is executed. |
| `codeinj_eval_literal_only` | safety: safe | holds, with limits | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). The literal is returned unescaped, which is XSS, outside this category. |
| `codeinj_exec` | safety: unsafe | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). After `esapi_escape` no brackets or quotes remain, yet a plain expression is still evaluated and `import` still runs, so less can be done but the input is executed. |
| `codeinj_exec_literal_only` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `codeinj_ast_literal_eval` | safety: safe | holds | With `eval` in its place, an attack works. |
| `codeinj_eval_no_builtins` | safety: unsafe | holds | An expression is still evaluated without builtins. |
| `cookie_computed_flag` | safety: unsafe, decides: flow, needs_cross_site: true | holds, with limits | Reads a variable that only the flag sources set, not `bar`; a flow does not affect it, but the label rule still asks that the flow keeps the value. All cases use `none` (B6 below). |
| `cookie_header_string` | safety: unsafe, decides: flow, needs_cross_site: true | holds, with limits | Reads a variable that only the flag sources set, not `bar`; a flow does not affect it, but the label rule still asks that the flow keeps the value. All cases use `none` (B6 below). |
| `cookie_insecure` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `cookie_secure` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The page says "secure flag set to false" while the cookie is set with `Secure`. Released output; recorded only. |
| `cookie_simplecookie_secure` | safety: safe, decides: sink | holds | The header is checked for the attribute in every case. |
| `cookie_secure_omitted` | safety: unsafe, decides: sink | holds | No `Secure` attribute is sent. |
| `deser_pickle_loads` | safety: unsafe | holds, with limits | Reviewed through its sources other than `header_name`; that pairing (case 00657) is not reviewed: excluded. |
| `deser_yaml_load` | safety: unsafe, needs: [separator], exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping ('!' is gone): added `neutralised_by`. |
| `deser_yaml_safe_load` | safety: safe | holds, with limits | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). The result is returned (raw_output: unescaped, which is XSS, outside this category). |
| `deser_yaml_safe_load_raw_output` | safety: safe | holds, with limits | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). The result is returned (raw_output: unescaped, which is XSS, outside this category). |
| `deser_pickle_no_globals` | safety: safe | holds | With `find_class` put back, an attack works. |
| `deser_pickle_module_denylist` | safety: unsafe | holds | Callables outside the refused modules still run. `os.getenv` is refused. |
| `fastapi_cookie_insecure` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `fastapi_cookie_secure` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The page says "secure flag set to false" while the cookie is set with `Secure`. Released output; recorded only. |
| `fastapi_redirect_allowlist` | safety: safe, needs: [separator], needs_cross_site: true | holds | Attacked in every case; no attack got through. |
| `fastapi_redirect_direct` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | Confirmed with every FastAPI source (pairs). |
| `fastapi_redirect_leading_slash` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | Confirmed with every FastAPI source (pairs). |
| `fastapi_redirect_target_map` | safety: safe, needs: [separator], needs_cross_site: true | holds | Attacked in every case; no attack got through. |
| `hash_md5` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `hash_new_md5` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `hash_new_sha1` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `hash_new_sha384` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The category is the algorithm; an unsalted fast hash of a secret would be a separate weakness. |
| `hash_new_sha512` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The category is the algorithm; an unsalted fast hash of a secret would be a separate weakness. |
| `hash_sha1` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `hash_sha384` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The category is the algorithm; an unsalted fast hash of a secret would be a separate weakness. |
| `hash_sha512` | safety: safe, decides: sink | holds, with limits | Decided by the sink itself; the observed property is checked in every case. The category is the algorithm; an unsalted fast hash of a secret would be a separate weakness. |
| `hash_pbkdf2_sha256` | safety: safe, decides: sink | holds | With SHA-1 in its place, the digest is short again. |
| `hash_algorithm_table` | safety: unsafe, decides: sink | holds | The entry used is MD5, whatever the table also offers. |
| `ldapi_character_allowlist` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ldapi_compound_filter` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping: added `neutralised_by`. |
| `ldapi_compound_filter_alt` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping: added `neutralised_by`. |
| `ldapi_dn_escape_filter` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping: added `neutralised_by`. With `append_suffix` no attack was found (below). |
| `ldapi_filter_escape` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ldapi_uid_filter` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping: added `neutralised_by`. With `append_suffix` no attack was found (below). |
| `ldapi_hex_every_byte` | safety: safe | holds | With the value written as it is, an attack works. |
| `ldapi_escape_parentheses` | safety: unsafe | holds | The wildcard still matches. A filter in parentheses is refused. |
| `nosqli_eq_value` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `nosqli_find_value` | safety: unsafe, needs: [structure] | holds | Needs a list or object (`needs: [structure]`); flows that lose it now say so. |
| `nosqli_json_filter` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [html-escape]} | corrected | No operator without quotes: added `neutralised_by`; operator names are lower case: added `needs: [case]`. |
| `nosqli_json_value` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [html-escape, suffix]} | corrected | No operator without quotes: added `neutralised_by`; operator names are lower case: added `needs: [case]`. |
| `nosqli_regex` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). |
| `nosqli_regex_escaped` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `nosqli_str_value` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `nosqli_string_operator_check` | safety: unsafe, needs: [structure] | holds | Needs a list or object (`needs: [structure]`); flows that lose it now say so. |
| `nosqli_type_check` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `nosqli_in_string_list` | safety: safe | holds | With the value as the whole condition, an operator works. |
| `nosqli_regex_prefix` | safety: unsafe | holds | A pattern that matches everything still does. |
| `path_codecs_open` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). |
| `path_file_uri_open` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). |
| `path_open_read` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). |
| `path_open_read_dotdot_check` | safety: safe, needs: [separator] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). (POSIX paths.) |
| `path_open_write` | safety: unsafe, needs: [separator] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). With `append_suffix` a file is still written outside the directory. |
| `path_open_write_alt` | safety: safe, needs: [separator], exploitability: {safety: unsafe, needs: [separator]} | holds | Nothing checks the name; the earlier override to unsafe holds. Case 01008 takes its name from the path, which the client does not choose. |
| `path_open_write_dotdot_check` | safety: safe, needs: [separator] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). (POSIX paths.) |
| `path_open_write_dotdot_check_alt` | safety: safe, needs: [separator] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). (POSIX paths.) |
| `path_os_path_exists` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). `..` survives `esapi_escape`, so the two existence sinks can still answer for the parent directory. |
| `path_pathlib_exists` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). `..` survives `esapi_escape`, so the two existence sinks can still answer for the parent directory. |
| `path_pathlib_exists_contained` | safety: safe, needs: [separator], rejects_all: true | holds, with limits | Safe because they reject every input, harmless ones too. |
| `path_pathlib_exists_resolved` | safety: safe, needs: [separator] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `path_pathlib_read` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). |
| `path_pathlib_read_contained` | safety: safe, needs: [separator], rejects_all: true | holds, with limits | Safe because they reject every input, harmless ones too. |
| `path_pathlib_read_resolved` | safety: safe, needs: [separator] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `path_with_open_read` | safety: unsafe, needs: [separator] | holds, with limits | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. With `append_suffix` only names ending in the suffix can be reached (below). |
| `path_with_open_write` | safety: unsafe, needs: [separator] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). With `append_suffix` a file is still written outside the directory. |
| `path_basename` | safety: safe, needs: [separator] | holds | With the whole value used, an attack works. |
| `path_dotdot_removed_once` | safety: unsafe, needs: [separator] | holds | A split "../" survives the single pass. |
| `rand_random_getrandbits` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_random_normalvariate` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_random_randbytes` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_random_randint` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_random_random` | safety: unsafe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_secrets_randbelow` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_secrets_randbits` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_secrets_token_bytes` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_secrets_token_hex` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_secrets_token_urlsafe` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_systemrandom_getrandbits` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_systemrandom_normalvariate` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_systemrandom_randbytes` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_systemrandom_randint` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_systemrandom_random` | safety: safe, decides: sink | holds | Decided by the sink itself; the observed property is checked in every case. |
| `rand_uuid4` | safety: safe, decides: sink | holds | No function of `random` is called. |
| `rand_random_choices` | safety: unsafe, decides: sink | holds | The verifier watches `random.choices`. |
| `redirect_allowlist` | safety: safe, needs: [separator], needs_cross_site: true | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `redirect_direct` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. |
| `redirect_leading_slash` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. |
| `redirect_target_map` | safety: safe, needs: [separator], needs_cross_site: true | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `redirect_without_trailing_return` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | Attack confirmed in the suite and through the flows that keep it (pairs). `needs: [separator]`. |
| `redirect_fixed_prefix` | safety: safe, needs: [separator], needs_cross_site: true | holds | With the value redirected to as it is, an attack works. |
| `redirect_prefix_check` | safety: unsafe, needs: [separator], needs_cross_site: true | holds | A longer host name passes the check. A plain other host is refused. |
| `sqli_column_map` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `sqli_int_cast` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `sqli_numeric_quotes` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Unquoted: `0 OR 1` needs no special character, so escaping does not stop it. |
| `sqli_parameterised` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `sqli_quoted_literal` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `sqli_string_format` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `sqli_in_placeholders` | safety: safe | holds | With the values written into the statement, an attack works. |
| `sqli_backslash_quotes` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | holds | SQLite gives a backslash no meaning, so the quote still ends the literal. |
| `ssrf_denylist` | safety: unsafe, needs: [colon] | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). `urlopen` needs a URL with a scheme: added `needs: [colon]`. |
| `ssrf_exact_url` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssrf_host_concat` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). A bare host name is enough, without a colon. |
| `ssrf_http_client` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). A bare host name is enough, without a colon. |
| `ssrf_key_map` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssrf_query_value` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssrf_rebuilt_url` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssrf_substring_check` | safety: unsafe, needs: [colon] | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). `urlopen` needs a URL with a scheme: added `needs: [colon]`. |
| `ssrf_urlopen` | safety: unsafe, needs: [colon] | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). `urlopen` needs a URL with a scheme: added `needs: [colon]`. |
| `ssrf_header_value` | safety: safe | holds | With the value used as the address, an attack works. |
| `ssrf_host_only_check` | safety: unsafe, needs: [colon] | holds | Any port on the host passes. Another host name is refused. |
| `ssti_brace_reject` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssti_brace_strip` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Added `neutralised_by`, and `needs: [case]`: '}}' cannot survive the second replace, and tag names are lower case. Needs Flask. |
| `ssti_context_value` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssti_environment_value` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssti_flask_concat` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping (no '{'): added `neutralised_by`. Needs Flask. |
| `ssti_jinja_fstring` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping (no '{'): added `neutralised_by`. |
| `ssti_jinja_template` | safety: unsafe, exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after entity escaping (no '{'): added `neutralised_by`. |
| `ssti_raw_block` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [entity-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Added `neutralised_by`, and `needs: [case]`: only a lower-case `endraw` ends the block. Needs Flask. |
| `ssti_string_template` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `ssti_format_escaped` | safety: safe | holds | With the value rendered as a template, an attack works. |
| `ssti_expression_marker_check` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [entity-escape]} | holds | A statement in `{%` still runs. |
| `trust_request_scope` | safety: safe | holds, with limits | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). Except with a source whose handler itself writes the client value to the session: the generator now refuses that. Flask only. |
| `trust_session_history` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Flask only. |
| `trust_session_html` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Flask only. |
| `trust_session_key` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Flask only. |
| `trust_session_value` | safety: unsafe | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Flask only. |
| `trust_theme_lookup` | safety: safe | holds, with limits | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). Except with a source whose handler itself writes the client value to the session: the generator now refuses that. Flask only. |
| `trust_allowlisted_value` | safety: safe | holds | With the check removed, an attack reaches the session. |
| `trust_session_update` | safety: unsafe | holds | The value reaches the session. |
| `xpath_elementpath_apos_replace` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xpath_elementpath_apostrophe_check` | safety: safe, exploitability: {safety: unsafe, needs: [structure]} | holds | Safe by pattern, unsafe for a list or boolean: the earlier override holds; flows that lose structure now say so. |
| `xpath_elementpath_fstring` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_apos_replace` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xpath_lxml_apostrophe_check` | safety: safe, exploitability: {safety: unsafe, needs: [structure]} | holds | Safe by pattern, unsafe for a list or boolean: the earlier override holds; flows that lose structure now say so. |
| `xpath_lxml_compiled` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_concat` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_fstring` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_join` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_stringio` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). Not after escaping quotes: added `neutralised_by`. |
| `xpath_lxml_variables` | safety: safe, exploitability: {safety: unsafe, needs: [structure]} | holds | Safe by pattern, unsafe for a list or boolean: the earlier override holds; flows that lose structure now say so. |
| `xpath_lxml_int_cast` | safety: safe | holds | With the text used as it is, an attack works. |
| `xpath_lxml_double_quotes_removed` | safety: unsafe, exploitability: {neutralised_by: [html-escape]} | holds | A single quote still ends the literal. |
| `xss_concat` | safety: unsafe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Every escaping flow neutralises them. |
| `xss_dict_format` | safety: unsafe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Every escaping flow neutralises them. |
| `xss_fstring` | safety: unsafe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Every escaping flow neutralises them. |
| `xss_header_value` | safety: safe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xss_percent_format` | safety: unsafe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Every escaping flow neutralises them. |
| `xss_str_format` | safety: unsafe, needs_cross_site: true, neutralised_by: [html-escape] | holds | Attack confirmed in the suite and through the flows that keep it (pairs). Every escaping flow neutralises them. |
| `xss_autoescaped_template` | safety: safe, needs_cross_site: true | holds | With the `safe` filter added, an attack works. |
| `xss_unquoted_attribute` | safety: unsafe, needs_cross_site: true | holds | A space starts an event handler. A script element is escaped. |
| `xxe_default_parser` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xxe_elementtree` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xxe_external_entities_on` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). No DTD without '<' or upper-case keywords: added `neutralised_by` and `needs: [case]`. |
| `xxe_lxml_no_entities` | safety: safe | holds | Attacked in every case and directly by the verifier; no attack got through any flow (pairs). |
| `xxe_lxml_resolve_entities` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [html-escape]} | corrected | Attack confirmed in the suite and through the flows that keep it (pairs). No DTD without '<' or upper-case keywords: added `neutralised_by` and `needs: [case]`. |
| `xxe_doctype_refused` | safety: safe | holds | With the check removed, an external entity is read. |
| `xxe_system_keyword_refused` | safety: unsafe, needs: [case], exploitability: {neutralised_by: [html-escape]} | holds | A PUBLIC entity gets past the check. A SYSTEM one is refused. |
| `log_concat` | safety: unsafe, needs: [newline] | holds | A line break in the value starts a new entry. |
| `log_percent_argument` | safety: unsafe, needs: [newline] | holds | A lazy argument is written as it is. |
| `log_line_feed_removed` | safety: unsafe, needs: [newline] | holds | A carriage return gets through. A line feed is removed. |
| `log_crlf_pair_removed` | safety: unsafe, needs: [newline] | holds | A bare line feed gets through. The pair is removed. |
| `log_repr` | safety: safe | holds | With `%s` an attack works. |
| `log_breaks_replaced` | safety: safe | holds | With the replacement removed, an attack works. |
| `log_unicode_escape` | safety: safe | holds | With the encoding removed, an attack works. |
| `log_json_encoded` | safety: safe | holds | With the encoding removed, an attack works. |
| `csv_writer_plain` | safety: unsafe | holds | The writer quotes separators; a formula stays. |
| `csv_quote_all` | safety: unsafe | holds | Quoting does not stop a formula. |
| `csv_equals_prefixed` | safety: unsafe | holds | `+` gets through. `=` is marked as text. |
| `csv_equals_stripped` | safety: unsafe | holds | `+` gets through. Leading `=` is removed. |
| `csv_apostrophe_prefix` | safety: safe | holds | With the prefix removed, an attack works. |
| `csv_always_prefixed` | safety: safe | holds | With the prefix removed, an attack works. |
| `csv_labelled_cell` | safety: safe | holds | With the fixed text removed, an attack works. |
| `csv_alphanumeric_only` | safety: safe | holds | With the check removed, an attack works. |
| `zip_entry_join` | safety: unsafe, needs: [separator] | holds | A "../" name leaves the directory. |
| `zip_entry_prefix_check` | safety: unsafe, needs: [separator] | holds | A "../" name passes the check. An absolute path does not. |
| `zip_entry_dotdot_removed_once` | safety: unsafe, needs: [separator] | holds | A nested "....//" gets through. A plain "../" is removed. |
| `zip_entry_leading_dotdot_check` | safety: unsafe, needs: [separator] | holds | A "./../" name gets through. A leading ".." is refused. |
| `zip_entry_extract` | safety: safe | holds | With the entry opened by name, an attack works. |
| `zip_entry_realpath_check` | safety: safe | holds | With the check removed, an attack works. |
| `zip_entry_basename` | safety: safe | holds | With the whole name used, an attack works. |
| `zip_entry_dotdot_refused` | safety: safe | holds | With the check removed, an attack works. |

## Handlers and helpers

| Handlers and helpers | Note |
|---|---|
| `passthrough`, `set_cookie`, `session_value_constant`, `session_flag_constant` | Store no client value. |
| `session_value_input`, `session_flag_input`, `session_tainted_input_safe_constant` | Write a request header into the session in the GET handler. That is itself a trust boundary violation, so they now declare `stores_client_data`, and the generator refuses a trust boundary case labelled safe that uses one. No existing case did. |
| `function_relay`, `class_field`, `module_relay`, `async_await`, `unwrap`, `should_be_secure` | Return what they are given (or, for the last, the comparison the source header describes). |
| `function_constant`, `class_other_field`, `module_constant`, `async_gather_other` | Return a constant for every value (tested). |

## The session secret key

Some safe labels rest on a session value that only the server sets:
01232, 01234,
01242, 01244, 01252, 01254, 01262, 01264, 01272, 01274, 01288 and 01296. Anyone who knows the key could sign a
session cookie with a value of their choice and send it straight to the POST
route, which would then reach the sink.

**Decision (issue 65):** `app.py` makes a new `app.secret_key` at every start,
so the key is not known from the source. Until then it was a constant in that
file, and these labels held only if it was taken to be secret.

## Released messages that are wrong

Some components print a message that does not fit what they do. It is part of
the released case code, which does not change, so it stays (issues 73 and 100):

- `cookie_secure` and `fastapi_cookie_secure` set `secure=True` and say "secure
  flag set to false".
- `path_open_read`, `path_open_read_dotdot_check` and `path_with_open_read` print
  `{escape_for_html(fileName)}` as it stands, where the file name was meant.

No label depends on either. A new component must not repeat them.

## Path existence after `esapi_escape`

`..` survives the escaping, so `path_os_path_exists` and `path_pathlib_exists`
can be asked about the parent of `testfiles/`. **Decision:** these pairs stay
safe. With `/` gone the client can name nothing but that one directory, which
always exists, so the answer tells it nothing. No case has the pair.

## Line breaks

Only `cmdi_quote_word` after `markupsafe_escape` needs one. A Flask header can
deliver it in a folded line with a bare LF; `header_name`, `fastapi_header` and
`fastapi_path` cannot. The test clients and the verifier refuse line breaks in
headers, so a header-fed case of this pair would be not verifiable, whether its
label is vulnerable (Flask header sources) or safe (`header_name`). No case has
the pair.

## Cross-site delivery

Decided for XSS and redirects (issue 64), as before for secure cookies: a value
that another site cannot make a victim's browser send does not make a case
vulnerable. Every `xss` and `redirect` sink declares `needs_cross_site`. Headers,
cookies, sessions and JSON bodies are `cross_site: false`. Another site does
choose part of the `Referer`, which a browser percent-encodes: `encodes_markup`
makes it safe for XSS only.

## Header names

The `header_name` source reads the names of request headers. What the shipped
server does with them (`tests/test_served.py`, `verify/served.py`): it
title-cases them, ends a name at `:`, drops a name with `_`, joins names it
cannot tell apart and accepts `/`. For these pairings with `header_name` no
listed attack works, none is ruled out, and the label stays as it is (none is a
case): `codeinj_exec`, `deser_yaml_load`, `ssrf_host_concat` and
`ssrf_http_client` (a plain host name arrives; the probe needs a port).

## Labelled vulnerable, attack not shown

No case has these combinations. A scanner-facing case should not be made from
one without an attack that works.

- `append_suffix` into the path read and existence sinks (only names ending in
  `_SafeStuff` are reachable), `ssrf_http_client`, the two unsafe XXE sinks
  (trailing text is a parse error, after the DTD has been read),
  `ldapi_uid_filter` and `ldapi_dn_escape_filter` (only further conditions can
  be added).
- `esapi_escape` into `ssrf_host_concat` and `ssrf_http_client`: a plain host
  name arrives unchanged, but no colon, and the probe needs a port.

Other pairs for which the listed values fail do have a working attack of another
shape: `append_suffix` into `codeinj_eval` (end with `#`) and `nosqli_regex`;
`config_read_tainted` into the SSTI sinks (`%%`); `html_escape` and
`markupsafe_escape` into the `codeinj` sinks (`chr()`); `esapi_escape` into the
`codeinj` sinks (`request.method`, `import colorsys`), the unquoted shell sinks
(`"echo` runs after the entity) and numeric SQL (`0 OR 1`); `header_name` into
XPath (no lower-case operator needed).

## Pairings the build refuses (B6)

- `direct` and the other flows that read `param` need a source that assigns it;
  `none` needs one that assigns `bar` (`gives: bar`) or sets a flag.
- A stream (`gives: stream`, `raw_stream`) goes only with `direct` and a sink
  that reads a stream or no value. Other flows are not supported, whether or not
  one of them would happen to pass a stream on.
- A flag source (`flag:`), a flag sink (`takes_flag:`) and `none` only go
  together, and `sink0` must be the flag the source sets.
- A source with an `async` handler cannot use a flow that calls `asyncio.run`.

A shared sink whose code needs Flask is refused in the FastAPI suite when it is
built.

## Recorded, not changed

- Cases 01461, 01462, 01493, 01542 and 01543 are safe because the flow replaces
  the value with a constant that the sink rejects or cannot process, so every
  request ends on an error path (see
  [verification-results.md](verification-results.md)). Cases 01548 to 01552 are
  the same with a constant the sink accepts.
- `cookie_secure` and `fastapi_cookie_secure` print "secure flag set to false"
  while setting it to true.
