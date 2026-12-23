# Tool results by source, flow and sink

Written by `verify/score.py` from a run over 2378 cases of the three suites together. Do not edit; see [tool-results.md](tool-results.md) for the run and for how a case is scored.

TPR is the share of vulnerable cases reported, FPR the share of safe cases reported. A source or flow is used in several categories, so its rates mix them; the rates by sink are the cleanest comparison. Small counts say little.

## Bandit, by source

| Source | TPR | FPR |
|---|---|---|
| `args` | 15.9% (11/69) | 9.6% (9/94) |
| `args_dict` | 0.0% (0/1) | 0.0% (0/4) |
| `args_getlist` | 26.3% (15/57) | 3.1% (3/98) |
| `constant_value` | 36.4% (4/11) | 6.3% (4/63) |
| `cookie` | 22.0% (9/41) | 5.6% (5/89) |
| `fastapi_body_any` | 40.0% (2/5) | 25.0% (10/40) |
| `fastapi_body_field` | 33.3% (4/12) | 22.2% (4/18) |
| `fastapi_cookie` | 45.5% (5/11) | 16.7% (3/18) |
| `fastapi_form` | 25.0% (4/16) | 30.0% (6/20) |
| `fastapi_form_list` | 16.7% (2/12) | 27.3% (3/11) |
| `fastapi_header` | 46.2% (6/13) | 18.8% (3/16) |
| `fastapi_int_query` | n/a | 28.6% (2/7) |
| `fastapi_path` | 33.3% (5/15) | 21.4% (3/14) |
| `fastapi_pattern_form` | n/a | 16.7% (1/6) |
| `fastapi_query` | 29.4% (5/17) | 18.8% (3/16) |
| `fastapi_query_list` | 18.2% (2/11) | 33.3% (4/12) |
| `fastapi_query_params` | 8.3% (1/12) | 27.3% (3/11) |
| `fastapi_request_json` | 0.0% (0/11) | 30.0% (3/10) |
| `fastapi_upload` | 9.1% (1/11) | 36.4% (4/11) |
| `form` | 26.5% (18/68) | 6.1% (6/99) |
| `form_body_parsed` | 0.0% (0/1) | 50.0% (2/4) |
| `form_getlist` | 19.5% (15/77) | 6.2% (6/97) |
| `form_items_loop` | 50.0% (1/2) | 33.3% (1/3) |
| `form_key_name` | 21.9% (7/32) | 3.1% (2/64) |
| `header` | 18.8% (9/48) | 10.8% (7/65) |
| `header_flag` | n/a | 0.0% (0/1) |
| `header_flag_discarded` | n/a | 0.0% (0/1) |
| `header_flag_helper` | n/a | 0.0% (0/1) |
| `header_flag_helper_discarded` | n/a | 0.0% (0/1) |
| `header_flag_string` | n/a | 0.0% (0/1) |
| `header_flag_string_discarded` | n/a | 0.0% (0/1) |
| `header_getlist` | 31.7% (13/41) | 1.7% (1/58) |
| `header_items_loop` | 0.0% (0/2) | 25.0% (1/4) |
| `header_name` | 28.0% (7/25) | 0.0% (0/27) |
| `json_body` | 18.2% (2/11) | 0.0% (0/12) |
| `json_body_discarded` | n/a | 28.6% (2/7) |
| `json_body_param` | 19.2% (5/26) | 15.0% (9/60) |
| `path_segment` | 50.0% (10/20) | 4.0% (4/99) |
| `query_string` | 17.1% (7/41) | 5.5% (4/73) |
| `raw_stream` | 100.0% (1/1) | 0.0% (0/2) |
| `referer` | 33.3% (1/3) | 0.0% (0/11) |
| `referer_getlist` | 50.0% (2/4) | 0.0% (0/7) |
| `session` | 50.0% (2/4) | 50.0% (1/2) |
| `session_discarded_other_key` | n/a | 40.0% (2/5) |
| `session_flag` | n/a | 0.0% (0/1) |
| `session_flag_discarded_read` | n/a | 0.0% (0/1) |
| `session_param` | 33.3% (3/9) | 33.3% (3/9) |
| `session_unwrapped` | 40.0% (2/5) | 0.0% (0/1) |
| `session_unwrapped_discarded_stored` | n/a | 42.9% (3/7) |
| `upload` | 28.6% (2/7) | 0.0% (0/2) |
| `upload_discarded` | n/a | 25.0% (2/8) |
| `upload_flag` | 0.0% (0/1) | n/a |
| `upload_flag_discarded` | n/a | 0.0% (0/1) |
| `upload_param` | 18.2% (2/11) | 33.3% (4/12) |
| `url_query_parsed` | 100.0% (1/1) | 25.0% (1/4) |
| `values_get` | 0.0% (0/3) | 25.0% (1/4) |
| `wrapper_form` | 18.5% (12/65) | 12.8% (11/86) |
| `wrapper_query` | 26.2% (11/42) | 12.1% (8/66) |
| `wsgi_environ` | 42.9% (3/7) | 0.0% (0/1) |
| `wsgi_environ_discarded` | n/a | 28.6% (2/7) |
| `wsgi_environ_param` | 30.0% (3/10) | 38.5% (5/13) |

## Bandit, by flow

| Flow | TPR | FPR |
|---|---|---|
| `always_true_condition` | 21.4% (6/28) | 7.1% (2/28) |
| `append_suffix` | 41.7% (5/12) | 0.0% (0/15) |
| `assign` | 30.6% (19/62) | 10.8% (12/111) |
| `async_await` | 23.5% (8/34) | 25.9% (7/27) |
| `async_gather_other` | n/a | 29.4% (5/17) |
| `base64_round_trip` | 12.5% (6/48) | 13.3% (8/60) |
| `class_field` | 18.4% (7/38) | 16.7% (5/30) |
| `class_other_field` | n/a | 18.8% (3/16) |
| `closure_discard` | n/a | 9.1% (1/11) |
| `closure_relay` | 53.3% (8/15) | 0.0% (0/8) |
| `comprehension_discard` | n/a | 20.0% (1/5) |
| `comprehension_relay` | 40.0% (2/5) | 0.0% (0/4) |
| `config_read_safe` | 55.6% (5/9) | 9.9% (7/71) |
| `config_read_tainted` | 13.5% (5/37) | 3.4% (1/29) |
| `context_manager_relay` | 40.0% (2/5) | 25.0% (1/4) |
| `copy_before_append` | 0.0% (0/11) | 17.1% (7/41) |
| `copy_before_append_value` | n/a | 33.3% (1/3) |
| `decorator_relay` | 28.6% (2/7) | 0.0% (0/4) |
| `dict_overwritten_safe` | 33.3% (2/6) | 7.9% (5/63) |
| `dict_read_tainted` | 25.0% (14/56) | 11.3% (6/53) |
| `direct` | 22.4% (11/49) | 14.3% (8/56) |
| `esapi_escape` | 50.0% (8/16) | 0.0% (0/20) |
| `function_constant` | n/a | 29.4% (5/17) |
| `function_constant_value` | n/a | 100.0% (1/1) |
| `function_relay` | 30.2% (13/43) | 20.9% (9/43) |
| `generator_discard` | n/a | 14.3% (1/7) |
| `generator_relay` | 12.5% (1/8) | 33.3% (1/3) |
| `hex_round_trip` | 25.0% (1/4) | 0.0% (0/5) |
| `html_escape` | 25.0% (3/12) | 0.0% (0/27) |
| `if_constant_safe` | 9.1% (1/11) | 7.9% (7/89) |
| `if_constant_safe_value` | n/a | 0.0% (0/1) |
| `list_pop_safe` | 45.5% (5/11) | 4.7% (3/64) |
| `list_pop_tainted` | 31.4% (11/35) | 10.3% (4/39) |
| `markupsafe_escape` | 50.0% (7/14) | 0.0% (0/17) |
| `match_safe` | 37.5% (3/8) | 6.4% (5/78) |
| `match_tainted` | 18.9% (7/37) | 2.8% (1/36) |
| `module_constant` | n/a | 25.0% (4/16) |
| `module_relay` | 15.2% (5/33) | 25.0% (8/32) |
| `none` | 31.4% (11/35) | 19.7% (12/61) |
| `not_in_condition` | 15.8% (6/38) | 7.9% (3/38) |
| `queue_discard` | n/a | 0.0% (0/7) |
| `queue_relay` | 36.4% (4/11) | 0.0% (0/8) |
| `slice_concatenation` | 21.8% (12/55) | 15.4% (8/52) |
| `split_first_word` | 31.6% (6/19) | 0.0% (0/20) |
| `superstring_slice` | 28.6% (4/14) | 4.5% (1/22) |
| `ternary_constant_safe` | 20.0% (1/5) | 6.5% (3/46) |
| `ternary_constant_tainted` | 10.7% (3/28) | 7.5% (3/40) |
| `thing_factory` | 3.0% (1/33) | 4.9% (2/41) |

## Bandit, by sink

| Sink | TPR | FPR |
|---|---|---|
| `cmdi_arg_list` | 100.0% (21/21) | 100.0% (11/11) |
| `cmdi_argv_no_shell` | n/a | 100.0% (5/5) |
| `cmdi_positional` | n/a | 100.0% (12/12) |
| `cmdi_quote_nested` | 100.0% (8/8) | 100.0% (2/2) |
| `cmdi_quote_word` | n/a | 100.0% (13/13) |
| `cmdi_semicolon_denylist` | 100.0% (4/4) | 100.0% (2/2) |
| `cmdi_shell_string` | 100.0% (17/17) | 100.0% (13/13) |
| `codeinj_ast_literal_eval` | n/a | 0.0% (0/5) |
| `codeinj_eval` | 0.0% (0/21) | 0.0% (0/12) |
| `codeinj_eval_literal_only` | n/a | 0.0% (0/20) |
| `codeinj_eval_no_builtins` | 0.0% (0/3) | 0.0% (0/4) |
| `codeinj_exec` | 0.0% (0/20) | 0.0% (0/10) |
| `codeinj_exec_literal_only` | n/a | 0.0% (0/16) |
| `cookie_computed_flag` | 0.0% (0/1) | 0.0% (0/7) |
| `cookie_header_string` | n/a | 0.0% (0/2) |
| `cookie_insecure` | 0.0% (0/32) | n/a |
| `cookie_secure` | n/a | 0.0% (0/25) |
| `cookie_secure_omitted` | 0.0% (0/7) | n/a |
| `cookie_simplecookie_secure` | n/a | 0.0% (0/7) |
| `csv_alphanumeric_only` | n/a | 0.0% (0/4) |
| `csv_always_prefixed` | n/a | 0.0% (0/4) |
| `csv_apostrophe_prefix` | n/a | 0.0% (0/4) |
| `csv_equals_prefixed` | 0.0% (0/4) | 0.0% (0/2) |
| `csv_equals_stripped` | 0.0% (0/4) | 0.0% (0/2) |
| `csv_labelled_cell` | n/a | 0.0% (0/4) |
| `csv_quote_all` | 0.0% (0/4) | 0.0% (0/2) |
| `csv_writer_plain` | 0.0% (0/4) | 0.0% (0/2) |
| `deser_pickle_loads` | 100.0% (25/25) | 100.0% (13/13) |
| `deser_pickle_module_denylist` | 100.0% (3/3) | 100.0% (5/5) |
| `deser_pickle_no_globals` | n/a | 100.0% (4/4) |
| `deser_yaml_load` | 0.0% (0/15) | 0.0% (0/9) |
| `deser_yaml_safe_load` | n/a | 0.0% (0/35) |
| `deser_yaml_safe_load_raw_output` | n/a | 0.0% (0/3) |
| `fastapi_cookie_insecure` | 0.0% (0/10) | n/a |
| `fastapi_cookie_secure` | n/a | 0.0% (0/10) |
| `fastapi_redirect_allowlist` | n/a | 0.0% (0/7) |
| `fastapi_redirect_direct` | 0.0% (0/5) | 0.0% (0/2) |
| `fastapi_redirect_leading_slash` | 0.0% (0/5) | 0.0% (0/2) |
| `fastapi_redirect_target_map` | n/a | 0.0% (0/7) |
| `hash_algorithm_table` | 0.0% (0/5) | n/a |
| `hash_md5` | 0.0% (0/21) | n/a |
| `hash_new_md5` | 0.0% (0/17) | n/a |
| `hash_new_sha1` | 0.0% (0/17) | n/a |
| `hash_new_sha384` | n/a | 0.0% (0/20) |
| `hash_new_sha512` | n/a | 0.0% (0/20) |
| `hash_pbkdf2_sha256` | n/a | 0.0% (0/6) |
| `hash_sha1` | 0.0% (0/24) | n/a |
| `hash_sha384` | n/a | 0.0% (0/22) |
| `hash_sha512` | n/a | 0.0% (0/33) |
| `ldapi_character_allowlist` | n/a | 0.0% (0/3) |
| `ldapi_compound_filter` | 0.0% (0/17) | 0.0% (0/16) |
| `ldapi_compound_filter_alt` | 0.0% (0/6) | 0.0% (0/6) |
| `ldapi_dn_escape_filter` | 0.0% (0/4) | 0.0% (0/4) |
| `ldapi_escape_parentheses` | 0.0% (0/4) | 0.0% (0/2) |
| `ldapi_filter_escape` | n/a | 0.0% (0/10) |
| `ldapi_hex_every_byte` | n/a | 0.0% (0/5) |
| `ldapi_uid_filter` | 0.0% (0/18) | 0.0% (0/10) |
| `log_breaks_replaced` | n/a | 0.0% (0/4) |
| `log_concat` | 0.0% (0/4) | 0.0% (0/2) |
| `log_crlf_pair_removed` | 0.0% (0/4) | 0.0% (0/2) |
| `log_json_encoded` | n/a | 0.0% (0/4) |
| `log_line_feed_removed` | 0.0% (0/4) | 0.0% (0/2) |
| `log_percent_argument` | 0.0% (0/4) | 0.0% (0/2) |
| `log_repr` | n/a | 0.0% (0/4) |
| `log_unicode_escape` | n/a | 0.0% (0/4) |
| `nosqli_eq_value` | n/a | 0.0% (0/3) |
| `nosqli_find_value` | 0.0% (0/3) | 0.0% (0/3) |
| `nosqli_in_string_list` | n/a | 0.0% (0/4) |
| `nosqli_json_filter` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_json_value` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_regex` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_regex_escaped` | n/a | 0.0% (0/4) |
| `nosqli_regex_prefix` | 0.0% (0/3) | 0.0% (0/2) |
| `nosqli_str_value` | n/a | 0.0% (0/3) |
| `nosqli_string_operator_check` | 0.0% (0/3) | 0.0% (0/3) |
| `nosqli_type_check` | n/a | 0.0% (0/4) |
| `path_basename` | n/a | 0.0% (0/4) |
| `path_codecs_open` | 0.0% (0/11) | 0.0% (0/5) |
| `path_dotdot_removed_once` | 0.0% (0/4) | 0.0% (0/2) |
| `path_file_uri_open` | 0.0% (0/6) | 0.0% (0/5) |
| `path_open_read` | 0.0% (0/14) | 0.0% (0/9) |
| `path_open_read_dotdot_check` | n/a | 0.0% (0/23) |
| `path_open_write` | 0.0% (0/10) | 0.0% (0/7) |
| `path_open_write_alt` | n/a | 0.0% (0/1) |
| `path_open_write_dotdot_check` | n/a | 0.0% (0/6) |
| `path_open_write_dotdot_check_alt` | n/a | 0.0% (0/4) |
| `path_os_path_exists` | 0.0% (0/5) | 0.0% (0/7) |
| `path_pathlib_exists` | 0.0% (0/8) | 0.0% (0/7) |
| `path_pathlib_exists_contained` | n/a | 0.0% (0/11) |
| `path_pathlib_exists_resolved` | n/a | 0.0% (0/3) |
| `path_pathlib_read` | 0.0% (0/14) | 0.0% (0/8) |
| `path_pathlib_read_contained` | n/a | 0.0% (0/18) |
| `path_pathlib_read_resolved` | n/a | 0.0% (0/12) |
| `path_with_open_read` | 0.0% (0/6) | 0.0% (0/4) |
| `path_with_open_write` | 0.0% (0/8) | 0.0% (0/5) |
| `rand_random_choices` | 100.0% (5/5) | n/a |
| `rand_random_getrandbits` | 100.0% (24/24) | n/a |
| `rand_random_normalvariate` | 0.0% (0/23) | n/a |
| `rand_random_randbytes` | 100.0% (20/20) | n/a |
| `rand_random_randint` | 100.0% (15/15) | n/a |
| `rand_random_random` | 100.0% (26/26) | n/a |
| `rand_secrets_randbelow` | n/a | 0.0% (0/29) |
| `rand_secrets_randbits` | n/a | 0.0% (0/16) |
| `rand_secrets_token_bytes` | n/a | 0.0% (0/32) |
| `rand_secrets_token_hex` | n/a | 0.0% (0/20) |
| `rand_secrets_token_urlsafe` | n/a | 0.0% (0/28) |
| `rand_systemrandom_getrandbits` | n/a | 0.0% (0/22) |
| `rand_systemrandom_normalvariate` | n/a | 0.0% (0/22) |
| `rand_systemrandom_randbytes` | n/a | 0.0% (0/25) |
| `rand_systemrandom_randint` | n/a | 0.0% (0/23) |
| `rand_systemrandom_random` | n/a | 0.0% (0/23) |
| `rand_uuid4` | n/a | 0.0% (0/6) |
| `redirect_allowlist` | n/a | 0.0% (0/17) |
| `redirect_direct` | 0.0% (0/8) | 0.0% (0/20) |
| `redirect_fixed_prefix` | n/a | 0.0% (0/5) |
| `redirect_leading_slash` | 0.0% (0/6) | 0.0% (0/5) |
| `redirect_prefix_check` | 0.0% (0/5) | 0.0% (0/3) |
| `redirect_target_map` | n/a | 0.0% (0/5) |
| `redirect_without_trailing_return` | 0.0% (0/4) | 0.0% (0/11) |
| `sqli_backslash_quotes` | 100.0% (8/8) | 100.0% (3/3) |
| `sqli_column_map` | n/a | 100.0% (10/10) |
| `sqli_in_placeholders` | n/a | 100.0% (5/5) |
| `sqli_int_cast` | n/a | 100.0% (10/10) |
| `sqli_numeric_quotes` | 100.0% (10/10) | 100.0% (5/5) |
| `sqli_parameterised` | n/a | 100.0% (25/25) |
| `sqli_quoted_literal` | n/a | 100.0% (10/10) |
| `sqli_string_format` | 100.0% (29/29) | 100.0% (13/13) |
| `ssrf_denylist` | 0.0% (0/2) | 0.0% (0/1) |
| `ssrf_exact_url` | n/a | 0.0% (0/4) |
| `ssrf_header_value` | n/a | 0.0% (0/4) |
| `ssrf_host_concat` | 0.0% (0/2) | 0.0% (0/1) |
| `ssrf_host_only_check` | 0.0% (0/3) | 0.0% (0/2) |
| `ssrf_http_client` | 0.0% (0/2) | 0.0% (0/1) |
| `ssrf_key_map` | n/a | 0.0% (0/3) |
| `ssrf_query_value` | n/a | 0.0% (0/4) |
| `ssrf_rebuilt_url` | n/a | 0.0% (0/3) |
| `ssrf_substring_check` | 0.0% (0/2) | 0.0% (0/1) |
| `ssrf_urlopen` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_brace_reject` | n/a | 0.0% (0/4) |
| `ssti_brace_strip` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_context_value` | n/a | 0.0% (0/4) |
| `ssti_environment_value` | n/a | 0.0% (0/3) |
| `ssti_expression_marker_check` | 0.0% (0/3) | 0.0% (0/2) |
| `ssti_flask_concat` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_format_escaped` | n/a | 0.0% (0/4) |
| `ssti_jinja_fstring` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_jinja_template` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_raw_block` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_string_template` | n/a | 0.0% (0/4) |
| `trust_allowlisted_value` | n/a | 0.0% (0/6) |
| `trust_request_scope` | n/a | 0.0% (0/3) |
| `trust_session_history` | 0.0% (0/4) | 0.0% (0/1) |
| `trust_session_html` | 0.0% (0/4) | 0.0% (0/2) |
| `trust_session_key` | 0.0% (0/14) | 0.0% (0/19) |
| `trust_session_update` | 0.0% (0/4) | 0.0% (0/2) |
| `trust_session_value` | 0.0% (0/14) | 0.0% (0/11) |
| `trust_theme_lookup` | n/a | 0.0% (0/3) |
| `xpath_elementpath_apos_replace` | n/a | 0.0% (0/18) |
| `xpath_elementpath_apostrophe_check` | n/a | 0.0% (0/17) |
| `xpath_elementpath_fstring` | 0.0% (0/12) | 0.0% (0/12) |
| `xpath_lxml_apos_replace` | n/a | 0.0% (0/18) |
| `xpath_lxml_apostrophe_check` | n/a | 0.0% (0/18) |
| `xpath_lxml_compiled` | 0.0% (0/9) | 0.0% (0/7) |
| `xpath_lxml_concat` | 0.0% (0/16) | 0.0% (0/9) |
| `xpath_lxml_double_quotes_removed` | 0.0% (0/3) | 0.0% (0/4) |
| `xpath_lxml_fstring` | 0.0% (0/13) | 0.0% (0/6) |
| `xpath_lxml_int_cast` | n/a | 0.0% (0/4) |
| `xpath_lxml_join` | 0.0% (0/6) | 0.0% (0/9) |
| `xpath_lxml_stringio` | 0.0% (0/11) | 0.0% (0/6) |
| `xpath_lxml_variables` | n/a | 0.0% (0/34) |
| `xss_autoescaped_template` | n/a | 0.0% (0/5) |
| `xss_concat` | 0.0% (0/8) | 0.0% (0/19) |
| `xss_dict_format` | 0.0% (0/10) | 0.0% (0/9) |
| `xss_fstring` | 0.0% (0/12) | 0.0% (0/13) |
| `xss_header_value` | n/a | 0.0% (0/18) |
| `xss_percent_format` | 0.0% (0/10) | 0.0% (0/16) |
| `xss_str_format` | 0.0% (0/9) | 0.0% (0/14) |
| `xss_unquoted_attribute` | 0.0% (0/4) | 0.0% (0/4) |
| `xxe_default_parser` | n/a | 0.0% (0/19) |
| `xxe_doctype_refused` | n/a | 0.0% (0/4) |
| `xxe_elementtree` | n/a | 0.0% (0/11) |
| `xxe_external_entities_on` | 0.0% (0/27) | 0.0% (0/21) |
| `xxe_lxml_no_entities` | n/a | 0.0% (0/11) |
| `xxe_lxml_resolve_entities` | 0.0% (0/10) | 0.0% (0/4) |
| `xxe_system_keyword_refused` | 0.0% (0/4) | 0.0% (0/3) |
| `zip_entry_basename` | n/a | 0.0% (0/4) |
| `zip_entry_dotdot_refused` | n/a | 0.0% (0/4) |
| `zip_entry_dotdot_removed_once` | 0.0% (0/4) | 0.0% (0/2) |
| `zip_entry_extract` | n/a | 0.0% (0/4) |
| `zip_entry_join` | 0.0% (0/4) | 0.0% (0/2) |
| `zip_entry_leading_dotdot_check` | 0.0% (0/4) | 0.0% (0/2) |
| `zip_entry_prefix_check` | 0.0% (0/4) | 0.0% (0/2) |
| `zip_entry_realpath_check` | n/a | 0.0% (0/4) |
