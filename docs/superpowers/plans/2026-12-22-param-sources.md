# Task 8: sources that assign `param` (issue 19)

`upload`, `json_body`, `session` and `wsgi_environ` assign `bar`, so they only
combine with the `none` flow. Four new sources deliver the same client value into
`param`. The originals are not edited. Cases 1307-1370; suite version 0.4.

## Components

Each is its original with `bar` replaced by `param`, header copied unchanged.

| Source | Header |
|---|---|
| `upload_param` | `{controllable: true, send: upload}` |
| `json_body_param` | `{controllable: true, send: json}` |
| `session_param` | `{controllable: true, handler: session_value_input, send: session_header}` |
| `wsgi_environ_param` | `{controllable: true, send: environ_header}` |

## Matrix

4 sources x 8 categories (cmdi, codeinj, deserialization, ldapi, pathtraver,
sqli, xpathi, xxe) x one vulnerable and one safe case. In these categories the
label depends on the source and the flow. A safe case is a safe sink behind a
value-keeping flow, or an unsafe sink behind a value-dropping flow.

Left out, and why:

- `trustbound` with `session_param`: its GET handler already stores the header in
  the session, which the probe searches, so the label would not depend on the flow.
- `xss` and `redirect` from header-fed sources: they would add cases to the open
  cross-site question in the long-run plan.
- `json_body_param` with a safe sink that assumes text: a JSON client can send a
  list or a boolean, which the probe does not try. `@emplid=$name` with a boolean
  matches every row, so JSON XPath safe cases use a value-dropping flow. The
  apostrophe checks are not used with JSON either (`in` on a list tests membership).
- `split_first_word` and `append_suffix`: they change payloads enough to stop them.
- `hash`, `weakrand`, `securecookie`: the sink decides, or the flow is not used.

Header-fed sources get single-line default values.

| Case | Source | Flow | Sink | Label |
|---|---|---|---|---|
| 1307 | upload_param | assign | cmdi_arg_list | vulnerable |
| 1308 | upload_param | if_constant_safe | cmdi_arg_list | safe |
| 1309 | upload_param | always_true_condition | codeinj_eval | vulnerable |
| 1310 | upload_param | list_pop_safe | codeinj_eval | safe |
| 1311 | upload_param | thing_factory | deser_yaml_load | vulnerable |
| 1312 | upload_param | dict_read_tainted | deser_yaml_safe_load_raw_output | safe |
| 1313 | upload_param | list_pop_tainted | ldapi_uid_filter | vulnerable |
| 1314 | upload_param | match_safe | ldapi_uid_filter | safe |
| 1315 | upload_param | slice_concatenation | path_open_read | vulnerable |
| 1316 | upload_param | base64_round_trip | path_pathlib_read_resolved | safe |
| 1317 | upload_param | config_read_tainted | sqli_string_format | vulnerable |
| 1318 | upload_param | ternary_constant_safe | sqli_string_format | safe |
| 1319 | upload_param | match_tainted | xpath_lxml_fstring | vulnerable |
| 1320 | upload_param | ternary_constant_tainted | xpath_lxml_variables | safe |
| 1321 | upload_param | not_in_condition | xxe_external_entities_on | vulnerable |
| 1322 | upload_param | dict_overwritten_safe | xxe_external_entities_on | safe |
| 1323 | json_body_param | superstring_slice | cmdi_arg_list | vulnerable |
| 1324 | json_body_param | copy_before_append | cmdi_arg_list | safe |
| 1325 | json_body_param | assign | codeinj_eval | vulnerable |
| 1326 | json_body_param | always_true_condition | codeinj_eval_literal_only | safe |
| 1327 | json_body_param | thing_factory | deser_yaml_load | vulnerable |
| 1328 | json_body_param | config_read_safe | deser_pickle_loads | safe |
| 1329 | json_body_param | dict_read_tainted | ldapi_uid_filter | vulnerable |
| 1330 | json_body_param | if_constant_safe | ldapi_uid_filter | safe |
| 1331 | json_body_param | list_pop_tainted | path_open_read | vulnerable |
| 1332 | json_body_param | list_pop_safe | path_open_read | safe |
| 1333 | json_body_param | slice_concatenation | sqli_string_format | vulnerable |
| 1334 | json_body_param | base64_round_trip | sqli_parameterised | safe |
| 1335 | json_body_param | config_read_tainted | xpath_lxml_fstring | vulnerable |
| 1336 | json_body_param | match_safe | xpath_lxml_fstring | safe |
| 1337 | json_body_param | match_tainted | xxe_external_entities_on | vulnerable |
| 1338 | json_body_param | ternary_constant_tainted | xxe_default_parser | safe |
| 1339 | session_param | not_in_condition | cmdi_shell_string | vulnerable |
| 1340 | session_param | ternary_constant_safe | cmdi_shell_string | safe |
| 1341 | session_param | superstring_slice | codeinj_exec | vulnerable |
| 1342 | session_param | dict_overwritten_safe | codeinj_exec | safe |
| 1343 | session_param | assign | deser_pickle_loads | vulnerable |
| 1344 | session_param | always_true_condition | deser_yaml_safe_load_raw_output | safe |
| 1345 | session_param | thing_factory | ldapi_compound_filter | vulnerable |
| 1346 | session_param | copy_before_append | ldapi_compound_filter | safe |
| 1347 | session_param | dict_read_tainted | path_pathlib_read | vulnerable |
| 1348 | session_param | list_pop_tainted | path_pathlib_read_resolved | safe |
| 1349 | session_param | slice_concatenation | sqli_string_format | vulnerable |
| 1350 | session_param | config_read_safe | sqli_string_format | safe |
| 1351 | session_param | base64_round_trip | xpath_lxml_concat | vulnerable |
| 1352 | session_param | config_read_tainted | xpath_lxml_variables | safe |
| 1353 | session_param | match_tainted | xxe_external_entities_on | vulnerable |
| 1354 | session_param | if_constant_safe | xxe_external_entities_on | safe |
| 1355 | wsgi_environ_param | ternary_constant_tainted | cmdi_shell_string | vulnerable |
| 1356 | wsgi_environ_param | list_pop_safe | cmdi_shell_string | safe |
| 1357 | wsgi_environ_param | not_in_condition | codeinj_exec | vulnerable |
| 1358 | wsgi_environ_param | superstring_slice | codeinj_exec_literal_only | safe |
| 1359 | wsgi_environ_param | assign | deser_pickle_loads | vulnerable |
| 1360 | wsgi_environ_param | match_safe | deser_pickle_loads | safe |
| 1361 | wsgi_environ_param | always_true_condition | ldapi_compound_filter | vulnerable |
| 1362 | wsgi_environ_param | ternary_constant_safe | ldapi_compound_filter | safe |
| 1363 | wsgi_environ_param | thing_factory | path_pathlib_read | vulnerable |
| 1364 | wsgi_environ_param | dict_overwritten_safe | path_pathlib_read | safe |
| 1365 | wsgi_environ_param | dict_read_tainted | sqli_string_format | vulnerable |
| 1366 | wsgi_environ_param | list_pop_tainted | sqli_parameterised | safe |
| 1367 | wsgi_environ_param | slice_concatenation | xpath_lxml_concat | vulnerable |
| 1368 | wsgi_environ_param | copy_before_append | xpath_lxml_concat | safe |
| 1369 | wsgi_environ_param | base64_round_trip | xxe_external_entities_on | vulnerable |
| 1370 | wsgi_environ_param | config_read_tainted | xxe_default_parser | safe |


## Tests

- `test_new_sources_have_their_coverage`: for each new source, separately for the
  vulnerable and the safe cases, at least 4 flows and 8 categories.
- `test_session_fed_trust_cases_are_not_safe`: no case labelled safe combines a
  trust sink with a handler that stores the client header in the session.
- `test_yaml_attack_is_checked_for_all_eight_cases`, renamed to `..._the_listed_cases`: 1312 and 1344 join the list.
- Gates: `generate --check`, `pytest -q`, `verify/run.sh` with 0 contradicted, the
  eight vulnerable upload cases added to `not_reached_by_crawler`, and a
  regenerated results document.
