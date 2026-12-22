# Task 11: balance (issue 23)

Accept, enforced by `tests/test_balance.py` over the main suite, per category:

- at least 60 distinct (source, flow, sink) combinations;
- at least 3 sinks, and the category's sinks include both safe and unsafe ones.
  This is the reading taken of "at least 3 sinks with both safe and unsafe
  present": `safety` is a property of the sink, and it is not required that each
  of the 3 sinks carries both labels (a sink that decides its own label cannot);
- a vulnerable share of the cases between 25% and 60%.

Suite stays 0.4. Cases are appended from 1455. No existing case or label changes.
The share is met by adding cases only.

## Counts, measured from the manifest

| Category | Combos now | Sinks now | Vulnerable now | Combos after | Sinks after | Vulnerable after |
|---|---|---|---|---|---|---|
| cmdi | 46 | 2 | 56.5% | 63 | 5 | 52.4% |
| codeinj | 73 | 4 | 38.4% | 73 | 4 | 38.4% |
| deserialization | 74 | 4 | 35.1% | 74 | 4 | 35.1% |
| hash | 151 | 8 | 47.0% | 151 | 8 | 47.0% |
| ldapi | 55 | 3 | 52.7% | 67 | 6 | 49.3% |
| pathtraver | 182 | 17 | 37.9% | 182 | 17 | 37.9% |
| redirect | 56 | 3 | 39.3% | 66 | 5 | 39.4% |
| securecookie | 49 | 4 | 51.0% | 61 | 4 | 49.2% |
| sqli | 46 | 2 | 39.1% | 63 | 6 | 39.7% |
| trustbound | 53 | 2 | 49.1% | 67 | 6 | 47.8% |
| weakrand | 326 | 15 | 30.4% | 326 | 15 | 30.4% |
| xpathi | 194 | 11 | 28.4% | 194 | 11 | 28.4% |
| xss | 89 | 6 | 34.8% | 89 | 6 | 34.8% |
| xxe | 58 | 2 | 36.2% | 69 | 5 | 36.2% |

`ldapi` and `trustbound` have no safe sink today, `cmdi` none either. `codeinj`,
`deserialization`, `hash`, `pathtraver`, `weakrand`, `xpathi` and `xss` already
pass. `redirect_without_trailing_return` and `ldapi_compound_filter_alt` are close
to other sinks, so `redirect` and `ldapi` get new patterns although their sink
count is met. `securecookie` needs cases only.

## New sinks

| Sink | Safety | Pattern |
|---|---|---|
| sqli_numeric_quotes | unsafe | quotes doubled, value used as a number |
| sqli_quoted_literal | safe | quotes doubled, value inside a quoted literal |
| sqli_int_cast | safe | `int()` before formatting |
| sqli_column_map | safe | column name taken from a map |
| cmdi_quote_nested | unsafe | `shlex.quote` result placed inside double quotes |
| cmdi_quote_word | safe | `shlex.quote` result as one shell word |
| cmdi_positional | safe | value passed to `sh -c` as a positional argument |
| xxe_lxml_resolve_entities | unsafe | lxml with `resolve_entities=True` |
| xxe_lxml_no_entities | safe | lxml with entities, DTD loading and network off |
| xxe_elementtree | safe | ElementTree, which fetches no external entity |
| ldapi_dn_escape_filter | unsafe | DN escaping used in a search filter; `*` survives |
| ldapi_filter_escape | safe | `escape_filter_chars` |
| ldapi_character_allowlist | safe | full match against letters, digits and spaces |
| trust_session_html | unsafe | HTML escaping, then stored in the session |
| trust_session_history | unsafe | appended to a list kept in the session |
| trust_theme_lookup | safe | only a server constant chosen by the value is stored |
| trust_request_scope | safe | value kept in `flask.g`; the session gets a constant |
| redirect_leading_slash | unsafe | requires a leading `/`, which `//host` has |
| redirect_target_map | safe | value selects one of fixed targets |

Every safe sink lists further attacks in its header (`attacks`), which the
verifier sends to each of its cases. For these to work in the main suite,
`attack_that_works` substitutes `@root` and `{case}` as `prepare` does.

## Case matrix

`header_name` and `upload` sources are not used. `redirect` is not fed from
header, cookie, session or environ sources, and no vulnerable redirect case is
fed from a JSON body (the open cross-site question: a victim's browser would not
send these for another site). Safe
sinks that reject input are not put behind value-dropping flows.

| Case | Category | Source | Flow | Sink | Label |
|---|---|---|---|---|---|
| 1455 | sqli | form | assign | sqli_numeric_quotes | vulnerable |
| 1456 | sqli | args | class_field | sqli_numeric_quotes | vulnerable |
| 1457 | sqli | cookie | dict_read_tainted | sqli_numeric_quotes | vulnerable |
| 1458 | sqli | header | function_relay | sqli_numeric_quotes | vulnerable |
| 1459 | sqli | wrapper_form | superstring_slice | sqli_numeric_quotes | vulnerable |
| 1460 | sqli | json_body_param | match_tainted | sqli_numeric_quotes | vulnerable |
| 1461 | sqli | query_string | copy_before_append | sqli_numeric_quotes | safe |
| 1462 | sqli | form_getlist | function_constant | sqli_numeric_quotes | safe |
| 1463 | sqli | form_getlist | function_relay | sqli_numeric_quotes | vulnerable |
| 1464 | sqli | json_body_param | assign | sqli_quoted_literal | safe |
| 1465 | sqli | form | module_relay | sqli_quoted_literal | safe |
| 1466 | sqli | header | slice_concatenation | sqli_quoted_literal | safe |
| 1467 | sqli | json_body_param | dict_read_tainted | sqli_int_cast | safe |
| 1468 | sqli | args | async_await | sqli_int_cast | safe |
| 1469 | sqli | cookie | ternary_constant_tainted | sqli_int_cast | safe |
| 1470 | sqli | json_body_param | list_pop_tainted | sqli_column_map | safe |
| 1471 | sqli | wrapper_query | not_in_condition | sqli_column_map | safe |
| 1472 | cmdi | args | assign | cmdi_quote_nested | vulnerable |
| 1473 | cmdi | cookie | class_field | cmdi_quote_nested | vulnerable |
| 1474 | cmdi | header | dict_read_tainted | cmdi_quote_nested | vulnerable |
| 1475 | cmdi | wrapper_form | function_relay | cmdi_quote_nested | vulnerable |
| 1476 | cmdi | json_body_param | match_tainted | cmdi_quote_nested | vulnerable |
| 1477 | cmdi | form_getlist | base64_round_trip | cmdi_quote_nested | vulnerable |
| 1478 | cmdi | query_string | copy_before_append | cmdi_quote_nested | safe |
| 1479 | cmdi | form | async_gather_other | cmdi_quote_nested | safe |
| 1480 | cmdi | form | async_await | cmdi_quote_nested | vulnerable |
| 1481 | cmdi | json_body_param | assign | cmdi_quote_word | safe |
| 1482 | cmdi | form | module_relay | cmdi_quote_word | safe |
| 1483 | cmdi | header | slice_concatenation | cmdi_quote_word | safe |
| 1484 | cmdi | cookie | ternary_constant_tainted | cmdi_quote_word | safe |
| 1485 | cmdi | json_body_param | dict_read_tainted | cmdi_positional | safe |
| 1486 | cmdi | args | async_await | cmdi_positional | safe |
| 1487 | cmdi | wrapper_query | not_in_condition | cmdi_positional | safe |
| 1488 | cmdi | form_key_name | list_pop_tainted | cmdi_positional | safe |
| 1489 | xxe | form | assign | xxe_lxml_resolve_entities | vulnerable |
| 1490 | xxe | args | class_field | xxe_lxml_resolve_entities | vulnerable |
| 1491 | xxe | cookie | dict_read_tainted | xxe_lxml_resolve_entities | vulnerable |
| 1492 | xxe | json_body_param | match_tainted | xxe_lxml_resolve_entities | vulnerable |
| 1493 | xxe | header | copy_before_append | xxe_lxml_resolve_entities | safe |
| 1494 | xxe | json_body_param | assign | xxe_lxml_no_entities | safe |
| 1495 | xxe | form | function_relay | xxe_lxml_no_entities | safe |
| 1496 | xxe | wrapper_form | slice_concatenation | xxe_lxml_no_entities | safe |
| 1497 | xxe | json_body_param | dict_read_tainted | xxe_elementtree | safe |
| 1498 | xxe | args | module_relay | xxe_elementtree | safe |
| 1499 | xxe | cookie | ternary_constant_tainted | xxe_elementtree | safe |
| 1500 | ldapi | form | assign | ldapi_dn_escape_filter | vulnerable |
| 1501 | ldapi | args | class_field | ldapi_dn_escape_filter | vulnerable |
| 1502 | ldapi | header | dict_read_tainted | ldapi_dn_escape_filter | vulnerable |
| 1503 | ldapi | json_body_param | match_tainted | ldapi_dn_escape_filter | vulnerable |
| 1504 | ldapi | cookie | copy_before_append | ldapi_dn_escape_filter | safe |
| 1505 | ldapi | query_string | if_constant_safe | ldapi_dn_escape_filter | safe |
| 1506 | ldapi | json_body_param | assign | ldapi_filter_escape | safe |
| 1507 | ldapi | form | function_relay | ldapi_filter_escape | safe |
| 1508 | ldapi | wrapper_form | slice_concatenation | ldapi_filter_escape | safe |
| 1509 | ldapi | json_body_param | dict_read_tainted | ldapi_character_allowlist | safe |
| 1510 | ldapi | args | module_relay | ldapi_character_allowlist | safe |
| 1511 | ldapi | cookie | ternary_constant_tainted | ldapi_character_allowlist | safe |
| 1512 | trustbound | form | assign | trust_session_html | vulnerable |
| 1513 | trustbound | args | dict_read_tainted | trust_session_html | vulnerable |
| 1514 | trustbound | json_body_param | match_tainted | trust_session_html | vulnerable |
| 1515 | trustbound | cookie | class_field | trust_session_history | vulnerable |
| 1516 | trustbound | header | function_relay | trust_session_history | vulnerable |
| 1517 | trustbound | wrapper_query | not_in_condition | trust_session_history | vulnerable |
| 1518 | trustbound | query_string | copy_before_append | trust_session_html | safe |
| 1519 | trustbound | wrapper_form | if_constant_safe | trust_session_history | safe |
| 1520 | trustbound | json_body_param | assign | trust_theme_lookup | safe |
| 1521 | trustbound | form | module_relay | trust_theme_lookup | safe |
| 1522 | trustbound | args | async_await | trust_theme_lookup | safe |
| 1523 | trustbound | json_body_param | dict_read_tainted | trust_request_scope | safe |
| 1524 | trustbound | header | ternary_constant_tainted | trust_request_scope | safe |
| 1525 | trustbound | cookie | list_pop_tainted | trust_request_scope | safe |
| 1526 | securecookie | args | assign | cookie_insecure | vulnerable |
| 1527 | securecookie | header | class_field | cookie_insecure | vulnerable |
| 1528 | securecookie | wrapper_form | module_relay | cookie_insecure | vulnerable |
| 1529 | securecookie | form_getlist | async_await | cookie_insecure | vulnerable |
| 1530 | securecookie | query_string | function_relay | cookie_insecure | vulnerable |
| 1531 | securecookie | form | class_field | cookie_secure | safe |
| 1532 | securecookie | cookie | async_await | cookie_secure | safe |
| 1533 | securecookie | args | module_relay | cookie_secure | safe |
| 1534 | securecookie | header | function_relay | cookie_secure | safe |
| 1535 | securecookie | wrapper_query | dict_read_tainted | cookie_secure | safe |
| 1536 | securecookie | args_getlist | match_tainted | cookie_secure | safe |
| 1537 | securecookie | form_key_name | not_in_condition | cookie_secure | safe |
| 1538 | redirect | form | assign | redirect_leading_slash | vulnerable |
| 1539 | redirect | args | class_field | redirect_leading_slash | vulnerable |
| 1540 | redirect | wrapper_form | dict_read_tainted | redirect_leading_slash | vulnerable |
| 1541 | redirect | args | match_tainted | redirect_leading_slash | vulnerable |
| 1542 | redirect | query_string | copy_before_append | redirect_leading_slash | safe |
| 1543 | redirect | form_getlist | if_constant_safe | redirect_leading_slash | safe |
| 1544 | redirect | json_body_param | assign | redirect_target_map | safe |
| 1545 | redirect | form | module_relay | redirect_target_map | safe |
| 1546 | redirect | args | slice_concatenation | redirect_target_map | safe |
| 1547 | redirect | wrapper_query | function_relay | redirect_target_map | safe |

## Tests

- `tests/test_balance.py`: the three conditions for every category.
- `tests/test_balance_sinks.py`: in process, every attack of a new safe sink
  fails for a form and a JSON delivery and gives no server error; each category's
  attacks include one that succeeds against its unsafe sink; a new unsafe sink
  does not fire on its harmless value; `attack_that_works` substitutes `@root`.
- Gates: `generate --check`, `pytest -q`, `verify/run.sh`, regenerated results
  document.
