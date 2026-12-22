# Task 9: flows across functions, classes, modules and async (issue 20)

Until now a flow rewrites `param` inside the handler. These eight flows move the
value across a boundary. Cases 1371-1454; the suite stays at 0.4.

## Components

| Kind | Keeps the value | Drops it | What the dropping flow returns |
|---|---|---|---|
| function | `function_relay` | `function_constant` | another element of a list |
| class | `class_field` | `class_other_field` | another attribute of the object |
| module | `module_relay` | `module_constant` | another entry of a table |
| async | `async_await` | `async_gather_other` | another result of `asyncio.gather` |

- A flow header may name a `helper:`, as a source header does. Each flow has one,
  with the flow's name.
- A helper is written into the case's module, unless its header says
  `module: <name>`. Then it is generated once as `helpers/generated/<name>.py`,
  and the flow imports it. `helpers/generated/*.py` joins `OWNED` in
  `generator/generate.py`.
- A keeping flow returns the object it was given, so no probe needs padding.
- A dropping flow passes `param` over the boundary and returns a constant. It
  does not branch on the value or call a method of it, so it drops empty values,
  lists, other non-strings and very long values alike.
- Generated code must not tell the two flows of a kind apart by name: both use
  the same identifiers and literals, and the two modules have unrelated neutral
  names (`shelf`, `drawer`). They differ only in which item is returned.
- Async uses `asyncio.run` in the synchronous handler. No new dependency.

## Matrix

For each kind and each of eight categories (sqli, cmdi, codeinj,
deserialization, ldapi, redirect, trustbound, xxe):

- the keeping flow before an unsafe sink: vulnerable;
- the dropping flow before the same sink, with the same source: safe;
- where the category has a safe sink (sqli, codeinj, deserialization, redirect,
  xxe), the keeping flow before it: safe.

Sources are the form and query ones, which only deliver strings, can be driven by
the crawler and need no header or cookie from a victim.

| Case | Source | Flow | Sink | Label |
|---|---|---|---|---|
| 1371 | form | function_relay | sqli_string_format | vulnerable |
| 1372 | form | function_constant | sqli_string_format | safe |
| 1373 | form | function_relay | sqli_parameterised | safe |
| 1374 | args | function_relay | cmdi_arg_list | vulnerable |
| 1375 | args | function_constant | cmdi_arg_list | safe |
| 1376 | wrapper_form | function_relay | codeinj_eval | vulnerable |
| 1377 | wrapper_form | function_constant | codeinj_eval | safe |
| 1378 | wrapper_form | function_relay | codeinj_eval_literal_only | safe |
| 1379 | wrapper_query | function_relay | deser_pickle_loads | vulnerable |
| 1380 | wrapper_query | function_constant | deser_pickle_loads | safe |
| 1381 | wrapper_query | function_relay | deser_yaml_safe_load | safe |
| 1382 | form_getlist | function_relay | ldapi_uid_filter | vulnerable |
| 1383 | form_getlist | function_constant | ldapi_uid_filter | safe |
| 1384 | args_getlist | function_relay | redirect_direct | vulnerable |
| 1385 | args_getlist | function_constant | redirect_direct | safe |
| 1386 | args_getlist | function_relay | redirect_allowlist | safe |
| 1387 | form | function_relay | trust_session_value | vulnerable |
| 1388 | form | function_constant | trust_session_value | safe |
| 1389 | args | function_relay | xxe_external_entities_on | vulnerable |
| 1390 | args | function_constant | xxe_external_entities_on | safe |
| 1391 | args | function_relay | xxe_default_parser | safe |
| 1392 | args | class_field | sqli_string_format | vulnerable |
| 1393 | args | class_other_field | sqli_string_format | safe |
| 1394 | args | class_field | sqli_parameterised | safe |
| 1395 | wrapper_form | class_field | cmdi_shell_string | vulnerable |
| 1396 | wrapper_form | class_other_field | cmdi_shell_string | safe |
| 1397 | wrapper_query | class_field | codeinj_exec | vulnerable |
| 1398 | wrapper_query | class_other_field | codeinj_exec | safe |
| 1399 | wrapper_query | class_field | codeinj_exec_literal_only | safe |
| 1400 | form_getlist | class_field | deser_yaml_load | vulnerable |
| 1401 | form_getlist | class_other_field | deser_yaml_load | safe |
| 1402 | form_getlist | class_field | deser_yaml_safe_load | safe |
| 1403 | args_getlist | class_field | ldapi_compound_filter | vulnerable |
| 1404 | args_getlist | class_other_field | ldapi_compound_filter | safe |
| 1405 | form | class_field | redirect_without_trailing_return | vulnerable |
| 1406 | form | class_other_field | redirect_without_trailing_return | safe |
| 1407 | form | class_field | redirect_allowlist | safe |
| 1408 | args | class_field | trust_session_key | vulnerable |
| 1409 | args | class_other_field | trust_session_key | safe |
| 1410 | wrapper_form | class_field | xxe_external_entities_on | vulnerable |
| 1411 | wrapper_form | class_other_field | xxe_external_entities_on | safe |
| 1412 | wrapper_form | class_field | xxe_default_parser | safe |
| 1413 | wrapper_form | module_relay | sqli_string_format | vulnerable |
| 1414 | wrapper_form | module_constant | sqli_string_format | safe |
| 1415 | wrapper_form | module_relay | sqli_parameterised | safe |
| 1416 | wrapper_query | module_relay | cmdi_arg_list | vulnerable |
| 1417 | wrapper_query | module_constant | cmdi_arg_list | safe |
| 1418 | form_getlist | module_relay | codeinj_eval | vulnerable |
| 1419 | form_getlist | module_constant | codeinj_eval | safe |
| 1420 | form_getlist | module_relay | codeinj_eval_literal_only | safe |
| 1421 | args_getlist | module_relay | deser_pickle_loads | vulnerable |
| 1422 | args_getlist | module_constant | deser_pickle_loads | safe |
| 1423 | args_getlist | module_relay | deser_yaml_safe_load | safe |
| 1424 | form | module_relay | ldapi_uid_filter | vulnerable |
| 1425 | form | module_constant | ldapi_uid_filter | safe |
| 1426 | args | module_relay | redirect_direct | vulnerable |
| 1427 | args | module_constant | redirect_direct | safe |
| 1428 | args | module_relay | redirect_allowlist | safe |
| 1429 | wrapper_form | module_relay | trust_session_value | vulnerable |
| 1430 | wrapper_form | module_constant | trust_session_value | safe |
| 1431 | wrapper_query | module_relay | xxe_external_entities_on | vulnerable |
| 1432 | wrapper_query | module_constant | xxe_external_entities_on | safe |
| 1433 | wrapper_query | module_relay | xxe_default_parser | safe |
| 1434 | wrapper_query | async_await | sqli_string_format | vulnerable |
| 1435 | wrapper_query | async_gather_other | sqli_string_format | safe |
| 1436 | wrapper_query | async_await | sqli_parameterised | safe |
| 1437 | form_getlist | async_await | cmdi_shell_string | vulnerable |
| 1438 | form_getlist | async_gather_other | cmdi_shell_string | safe |
| 1439 | args_getlist | async_await | codeinj_exec | vulnerable |
| 1440 | args_getlist | async_gather_other | codeinj_exec | safe |
| 1441 | args_getlist | async_await | codeinj_exec_literal_only | safe |
| 1442 | form | async_await | deser_yaml_load | vulnerable |
| 1443 | form | async_gather_other | deser_yaml_load | safe |
| 1444 | form | async_await | deser_yaml_safe_load | safe |
| 1445 | args | async_await | ldapi_compound_filter | vulnerable |
| 1446 | args | async_gather_other | ldapi_compound_filter | safe |
| 1447 | wrapper_form | async_await | redirect_without_trailing_return | vulnerable |
| 1448 | wrapper_form | async_gather_other | redirect_without_trailing_return | safe |
| 1449 | wrapper_form | async_await | redirect_allowlist | safe |
| 1450 | wrapper_query | async_await | trust_session_key | vulnerable |
| 1451 | wrapper_query | async_gather_other | trust_session_key | safe |
| 1452 | form_getlist | async_await | xxe_external_entities_on | vulnerable |
| 1453 | form_getlist | async_gather_other | xxe_external_entities_on | safe |
| 1454 | form_getlist | async_await | xxe_default_parser | safe |

## Tests (`tests/test_flows.py`, written first)

- Acceptance: each kind's keeping flow is in vulnerable cases, and its dropping
  flow in safe cases before an unsafe sink that the flow decides, each in at
  least 6 categories; each keeping flow also has a safe case.
- Each dropping flow gives one constant for empty, `None`, lists, booleans,
  numbers, mappings, very long values and every probe payload. Each keeping flow
  returns the value itself.
- The generated modules are exactly those the cases import; a stale file in
  `helpers/generated/` is reported; pyflakes checks that directory too.
- Gates: `generate --check`, `pytest -q`, `verify/run.sh` with 0 contradicted and
  every new case confirmed, the regenerated results document.
