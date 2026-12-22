# Experimental categories: ssrf, ssti, nosqli (Task 10, issue 21)

Part of [2026-12-22-long-run.md](2026-12-22-long-run.md). A suite of its own, so
that scores of the main suite stay usable.

## Components

| Part | Where |
|---|---|
| Manifest, numbers from 5001, `suite: experimental`, version 0.1, exploitability labels | `generator/manifests/experimental.yaml` |
| Outputs | `testcode_experimental/`, `templates/web/{ssrf,ssti,nosqli}-00/`, `expectedresults-experimental-0.1.csv`, `data/benchmark-crawler-experimental.xml`, `data/openapi-experimental.yaml` |
| Sinks | `generator/components/sinks/{ssrf,ssti,nosqli}_*.py.j2` |
| Outbound settings for SSRF (port of the allowed backend, opener without redirects and proxies) | `helpers/outbound.py` |
| In-memory user collection (`mongomock`, imported when called) | `helpers/db_mongo.py` |
| Label rule: a sink may need `structure`; string-only sources `cannot_carry` it | component headers |
| Verifier: every suite with its own manifest, crawler file, expected list and gate; two loopback listeners; extra attacks on every safe case | `verify/probe.py`, `verify/listeners.py` |

Packages: `mongomock==4.3.0` and its dependencies, pinned. SSRF uses the
standard library (`urllib.request`, `http.client`).

`helpers/generated/` is shared and stays owned by the main suite; the new suite
reuses only modules the main suite already generates.

## Sinks

| Sink | Label | What it does | Payload that works / why none does |
|---|---|---|---|
| `ssrf_urlopen` | unsafe | opens the value | any URL |
| `ssrf_host_concat` | unsafe | `http://` + value + `/status` | a host and port |
| `ssrf_http_client` | unsafe | `HTTPConnection(value)` | a host and port |
| `ssrf_substring_check` | unsafe | requires the backend's address somewhere in the URL | address in the query string |
| `ssrf_denylist` | unsafe | rejects `127.0.0.1` and `localhost` | `127.1` |
| `ssrf_key_map` | safe | value selects a fixed URL | only keys |
| `ssrf_exact_url` | safe | value must equal a fixed URL; the constant is opened | only exact text |
| `ssrf_rebuilt_url` | safe | scheme, netloc, path compared; URL rebuilt from constants | host and path fixed |
| `ssrf_query_value` | safe | value percent-encoded into the query of a fixed URL | only the query |
| `ssti_flask_concat` | unsafe | value concatenated into `render_template_string` | `{{6*7}}` |
| `ssti_jinja_fstring` | unsafe | f-string template, autoescape on | `{{6*7}}` |
| `ssti_jinja_template` | unsafe | value is the template | `{{6*7}}` |
| `ssti_brace_strip` | unsafe | removes `{{` and `}}` | `{%print(6*7)%}` |
| `ssti_raw_block` | unsafe | wraps value in `{% raw %}` | `{%endraw%}{{6*7}}{%raw%}` |
| `ssti_context_value` | safe | constant template, value as data | data is not evaluated |
| `ssti_environment_value` | safe | the same with `jinja2.Environment` | same |
| `ssti_brace_reject` | safe | rejects non-strings and any `{` | all Jinja delimiters start with `{` |
| `ssti_string_template` | safe | `string.Template` | no expressions |
| `nosqli_find_value` | unsafe, needs structure | value is the field condition | `{"$ne": null}` as an object |
| `nosqli_string_operator_check` | unsafe, needs structure | checks only strings for `$` | the same object |
| `nosqli_json_filter` | unsafe | `$eq` filter built by concatenation, then parsed | closes the operator object; the last key wins |
| `nosqli_json_value` | unsafe | value parsed as JSON | `{"$ne":null}` |
| `nosqli_regex` | unsafe | value is a `$regex` | `.*` |
| `nosqli_str_value` | safe | `str(value)` | always a string |
| `nosqli_type_check` | safe | rejects non-strings | only strings |
| `nosqli_eq_value` | safe | `{'$eq': value}` | operand is literal |
| `nosqli_regex_escaped` | safe | anchored `re.escape(str(value))` | only the exact text |

## Case matrix

`V` is vulnerable, `S` safe. Keeping flows: none, assign, function_relay,
class_field, module_relay, async_await, dict_read_tainted, base64_round_trip,
slice_concatenation. Dropping flows: if_constant_safe, match_safe,
function_constant, class_other_field, module_constant, async_gather_other,
copy_before_append, config_read_safe. Sources: form, args, cookie, header,
form_getlist, args_getlist, wrapper_form, json_body_param.

| Numbers | Category | Cases |
|---|---|---|
| 5001 on | ssrf | each unsafe sink: 2 V through keeping flows, 1 S through a dropping flow; 3 S per safe sink; a few more sources |
| after it | ssti | the same pattern |
| after it | nosqli | the same pattern; each sink that needs structure also gets a string source (S), and is V only with `json_body_param` |

At least 20 cases per category. The exact rows are the manifest. Cases 5088 to
5094 give every safe sink a `json_body_param` case through a flow that passes
objects on, so that non-string values reach it.

Excluded combinations: `esapi_escape` (encodes `{`, `:`, `/`); flows that do not
pass an object through, between `json_body_param` and a sink that needs
structure; `append_suffix` before `ssrf_http_client` and the JSON sinks.

## Verification

- SSRF: an allowed backend and an attack listener, both on loopback. Exploited
  means a connection to the attack listener, or a backend path outside the
  allowed ones. While this suite is probed, sockets refuse anything off
  loopback and no host name but `localhost` is resolved.
- SSTI: `PROBE{{6*7}}`, expecting `PROBE42`.
- NoSQL: `User02` in the answer. An object payload is decoded only for JSON
  sources. The crawler can only send strings, so object cases are listed under
  `not_reached_by_crawler`.
- Every safe case is also sent each entry of the category's and the sink's
  `attacks` list, non-string JSON values included; any success contradicts it.

## Tests (written first)

`tests/test_experimental.py`: suite layout and names; `--check` covers both
suites and neither deletes the other's files; at least 20 cases per category,
both labels; main results use only the scorer's category ids; structure rule;
object cases use flows that pass objects through; every safe case withstands the
attacks in process; unsafe sinks fall to their probe; per-suite gate; report
section; the app starts without `mongomock`; the categories patch matches
`categories.yaml` and, with `BENCHMARKUTILS_DIR` set, passes `git apply --check`
on a fresh clone.
