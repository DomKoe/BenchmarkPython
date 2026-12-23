# Tool results by source, flow and sink

Written by `verify/score.py` from a run over 1943 cases of the three suites together. Do not edit; see [tool-results.md](tool-results.md) for the run and for how a case is scored.

TPR is the share of vulnerable cases reported, FPR the share of safe cases reported. A source or flow is used in several categories, so its rates mix them; the rates by sink are the cleanest comparison. Small counts say little.

## Bandit, by source

| Source | TPR | FPR |
|---|---|---|
| `args` | 18.8% (9/48) | 8.9% (7/79) |
| `args_getlist` | 25.6% (11/43) | 4.1% (3/74) |
| `constant_value` | 36.4% (4/11) | 6.3% (4/63) |
| `cookie` | 22.2% (8/36) | 5.5% (4/73) |
| `fastapi_body_any` | 40.0% (2/5) | 32.3% (10/31) |
| `fastapi_body_field` | 14.3% (1/7) | 26.7% (4/15) |
| `fastapi_cookie` | 37.5% (3/8) | 23.1% (3/13) |
| `fastapi_form` | 16.7% (2/12) | 30.8% (4/13) |
| `fastapi_form_list` | 16.7% (2/12) | 27.3% (3/11) |
| `fastapi_header` | 33.3% (4/12) | 33.3% (3/9) |
| `fastapi_int_query` | n/a | 28.6% (2/7) |
| `fastapi_path` | 25.0% (3/12) | 30.0% (3/10) |
| `fastapi_pattern_form` | n/a | 16.7% (1/6) |
| `fastapi_query` | 23.1% (3/13) | 25.0% (3/12) |
| `fastapi_query_list` | 18.2% (2/11) | 33.3% (4/12) |
| `fastapi_query_params` | 8.3% (1/12) | 27.3% (3/11) |
| `fastapi_request_json` | 0.0% (0/11) | 30.0% (3/10) |
| `fastapi_upload` | 9.1% (1/11) | 36.4% (4/11) |
| `form` | 27.7% (13/47) | 7.1% (6/84) |
| `form_getlist` | 23.0% (14/61) | 5.2% (4/77) |
| `form_key_name` | 20.0% (6/30) | 1.7% (1/59) |
| `header` | 20.0% (9/45) | 10.0% (5/50) |
| `header_flag` | n/a | 0.0% (0/1) |
| `header_flag_discarded` | n/a | 0.0% (0/1) |
| `header_flag_helper` | n/a | 0.0% (0/1) |
| `header_flag_helper_discarded` | n/a | 0.0% (0/1) |
| `header_flag_string` | n/a | 0.0% (0/1) |
| `header_flag_string_discarded` | n/a | 0.0% (0/1) |
| `header_getlist` | 30.0% (12/40) | 0.0% (0/53) |
| `header_name` | 25.9% (7/27) | 0.0% (0/25) |
| `json_body` | 25.0% (2/8) | n/a |
| `json_body_discarded` | n/a | 33.3% (2/6) |
| `json_body_param` | 19.0% (4/21) | 23.5% (8/34) |
| `path_segment` | 55.6% (10/18) | 4.3% (4/94) |
| `query_string` | 18.4% (7/38) | 4.4% (3/68) |
| `raw_stream` | 100.0% (1/1) | 0.0% (0/1) |
| `referer` | 0.0% (0/3) | 0.0% (0/4) |
| `referer_getlist` | 0.0% (0/4) | 0.0% (0/1) |
| `session` | 40.0% (2/5) | n/a |
| `session_discarded_other_key` | n/a | 40.0% (2/5) |
| `session_flag` | n/a | 0.0% (0/1) |
| `session_flag_discarded_read` | n/a | 0.0% (0/1) |
| `session_param` | 37.5% (3/8) | 25.0% (2/8) |
| `session_unwrapped` | 33.3% (2/6) | n/a |
| `session_unwrapped_discarded_stored` | n/a | 33.3% (2/6) |
| `upload` | 28.6% (2/7) | n/a |
| `upload_discarded` | n/a | 28.6% (2/7) |
| `upload_flag` | 0.0% (0/1) | n/a |
| `upload_flag_discarded` | n/a | 0.0% (0/1) |
| `upload_param` | 25.0% (2/8) | 25.0% (2/8) |
| `wrapper_form` | 20.8% (10/48) | 12.1% (8/66) |
| `wrapper_query` | 23.7% (9/38) | 11.3% (7/62) |
| `wsgi_environ` | 33.3% (2/6) | n/a |
| `wsgi_environ_discarded` | n/a | 33.3% (2/6) |
| `wsgi_environ_param` | 37.5% (3/8) | 37.5% (3/8) |

## Bandit, by flow

| Flow | TPR | FPR |
|---|---|---|
| `always_true_condition` | 23.1% (6/26) | 9.1% (2/22) |
| `append_suffix` | 44.4% (4/9) | 0.0% (0/15) |
| `assign` | 29.3% (17/58) | 13.9% (11/79) |
| `async_await` | 20.7% (6/29) | 33.3% (7/21) |
| `async_gather_other` | n/a | 29.4% (5/17) |
| `base64_round_trip` | 12.5% (6/48) | 15.7% (8/51) |
| `class_field` | 23.3% (7/30) | 18.5% (5/27) |
| `class_other_field` | n/a | 18.8% (3/16) |
| `config_read_safe` | 55.6% (5/9) | 9.5% (6/63) |
| `config_read_tainted` | 13.5% (5/37) | 4.8% (1/21) |
| `copy_before_append` | 0.0% (0/11) | 17.1% (6/35) |
| `copy_before_append_value` | n/a | 33.3% (1/3) |
| `dict_overwritten_safe` | 33.3% (2/6) | 7.3% (4/55) |
| `dict_read_tainted` | 25.5% (14/55) | 13.0% (6/46) |
| `direct` | 20.9% (9/43) | 12.5% (6/48) |
| `esapi_escape` | 46.2% (6/13) | 0.0% (0/20) |
| `function_constant` | n/a | 29.4% (5/17) |
| `function_constant_value` | n/a | 100.0% (1/1) |
| `function_relay` | 33.3% (10/30) | 17.2% (5/29) |
| `html_escape` | 25.0% (2/8) | 0.0% (0/27) |
| `if_constant_safe` | 0.0% (0/7) | 6.5% (4/62) |
| `if_constant_safe_value` | n/a | 0.0% (0/1) |
| `list_pop_safe` | 45.5% (5/11) | 5.2% (3/58) |
| `list_pop_tainted` | 33.3% (11/33) | 9.1% (3/33) |
| `markupsafe_escape` | 66.7% (6/9) | 0.0% (0/17) |
| `match_safe` | 37.5% (3/8) | 5.6% (4/71) |
| `match_tainted` | 21.2% (7/33) | 3.2% (1/31) |
| `module_constant` | n/a | 25.0% (4/16) |
| `module_relay` | 18.5% (5/27) | 22.2% (6/27) |
| `none` | 30.3% (10/33) | 25.6% (10/39) |
| `not_in_condition` | 17.1% (6/35) | 5.9% (2/34) |
| `slice_concatenation` | 21.6% (11/51) | 17.0% (8/47) |
| `split_first_word` | 33.3% (5/15) | 0.0% (0/20) |
| `superstring_slice` | 36.4% (4/11) | 0.0% (0/17) |
| `ternary_constant_safe` | 0.0% (0/4) | 4.8% (2/42) |
| `ternary_constant_tainted` | 12.5% (3/24) | 5.6% (2/36) |
| `thing_factory` | 3.4% (1/29) | 0.0% (0/37) |

## Bandit, by sink

| Sink | TPR | FPR |
|---|---|---|
| `cmdi_arg_list` | 100.0% (20/20) | 100.0% (11/11) |
| `cmdi_positional` | n/a | 100.0% (11/11) |
| `cmdi_quote_nested` | 100.0% (7/7) | 100.0% (2/2) |
| `cmdi_quote_word` | n/a | 100.0% (11/11) |
| `cmdi_shell_string` | 100.0% (16/16) | 100.0% (13/13) |
| `codeinj_eval` | 0.0% (0/19) | 0.0% (0/11) |
| `codeinj_eval_literal_only` | n/a | 0.0% (0/20) |
| `codeinj_exec` | 0.0% (0/19) | 0.0% (0/10) |
| `codeinj_exec_literal_only` | n/a | 0.0% (0/15) |
| `cookie_computed_flag` | 0.0% (0/1) | 0.0% (0/7) |
| `cookie_header_string` | n/a | 0.0% (0/2) |
| `cookie_insecure` | 0.0% (0/29) | n/a |
| `cookie_secure` | n/a | 0.0% (0/22) |
| `deser_pickle_loads` | 100.0% (22/22) | 100.0% (13/13) |
| `deser_yaml_load` | 0.0% (0/14) | 0.0% (0/9) |
| `deser_yaml_safe_load` | n/a | 0.0% (0/34) |
| `deser_yaml_safe_load_raw_output` | n/a | 0.0% (0/3) |
| `fastapi_cookie_insecure` | 0.0% (0/4) | n/a |
| `fastapi_cookie_secure` | n/a | 0.0% (0/5) |
| `fastapi_redirect_allowlist` | n/a | 0.0% (0/7) |
| `fastapi_redirect_direct` | 0.0% (0/5) | 0.0% (0/2) |
| `fastapi_redirect_leading_slash` | 0.0% (0/5) | 0.0% (0/2) |
| `fastapi_redirect_target_map` | n/a | 0.0% (0/7) |
| `hash_md5` | 0.0% (0/21) | n/a |
| `hash_new_md5` | 0.0% (0/17) | n/a |
| `hash_new_sha1` | 0.0% (0/17) | n/a |
| `hash_new_sha384` | n/a | 0.0% (0/18) |
| `hash_new_sha512` | n/a | 0.0% (0/17) |
| `hash_sha1` | 0.0% (0/24) | n/a |
| `hash_sha384` | n/a | 0.0% (0/19) |
| `hash_sha512` | n/a | 0.0% (0/31) |
| `ldapi_character_allowlist` | n/a | 0.0% (0/3) |
| `ldapi_compound_filter` | 0.0% (0/17) | 0.0% (0/16) |
| `ldapi_compound_filter_alt` | 0.0% (0/5) | 0.0% (0/5) |
| `ldapi_dn_escape_filter` | 0.0% (0/4) | 0.0% (0/2) |
| `ldapi_filter_escape` | n/a | 0.0% (0/10) |
| `ldapi_uid_filter` | 0.0% (0/17) | 0.0% (0/9) |
| `nosqli_eq_value` | n/a | 0.0% (0/3) |
| `nosqli_find_value` | 0.0% (0/3) | 0.0% (0/3) |
| `nosqli_json_filter` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_json_value` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_regex` | 0.0% (0/2) | 0.0% (0/1) |
| `nosqli_regex_escaped` | n/a | 0.0% (0/4) |
| `nosqli_str_value` | n/a | 0.0% (0/3) |
| `nosqli_string_operator_check` | 0.0% (0/3) | 0.0% (0/3) |
| `nosqli_type_check` | n/a | 0.0% (0/4) |
| `path_codecs_open` | 0.0% (0/10) | 0.0% (0/5) |
| `path_file_uri_open` | 0.0% (0/6) | 0.0% (0/5) |
| `path_open_read` | 0.0% (0/14) | 0.0% (0/9) |
| `path_open_read_dotdot_check` | n/a | 0.0% (0/22) |
| `path_open_write` | 0.0% (0/10) | 0.0% (0/7) |
| `path_open_write_alt` | n/a | 0.0% (0/1) |
| `path_open_write_dotdot_check` | n/a | 0.0% (0/6) |
| `path_open_write_dotdot_check_alt` | n/a | 0.0% (0/3) |
| `path_os_path_exists` | 0.0% (0/5) | 0.0% (0/6) |
| `path_pathlib_exists` | 0.0% (0/8) | 0.0% (0/7) |
| `path_pathlib_exists_contained` | n/a | 0.0% (0/11) |
| `path_pathlib_exists_resolved` | n/a | 0.0% (0/3) |
| `path_pathlib_read` | 0.0% (0/13) | 0.0% (0/7) |
| `path_pathlib_read_contained` | n/a | 0.0% (0/18) |
| `path_pathlib_read_resolved` | n/a | 0.0% (0/12) |
| `path_with_open_read` | 0.0% (0/6) | 0.0% (0/4) |
| `path_with_open_write` | 0.0% (0/7) | 0.0% (0/5) |
| `rand_random_getrandbits` | 100.0% (23/23) | n/a |
| `rand_random_normalvariate` | 0.0% (0/22) | n/a |
| `rand_random_randbytes` | 100.0% (19/19) | n/a |
| `rand_random_randint` | 100.0% (14/14) | n/a |
| `rand_random_random` | 100.0% (25/25) | n/a |
| `rand_secrets_randbelow` | n/a | 0.0% (0/27) |
| `rand_secrets_randbits` | n/a | 0.0% (0/14) |
| `rand_secrets_token_bytes` | n/a | 0.0% (0/30) |
| `rand_secrets_token_hex` | n/a | 0.0% (0/20) |
| `rand_secrets_token_urlsafe` | n/a | 0.0% (0/28) |
| `rand_systemrandom_getrandbits` | n/a | 0.0% (0/22) |
| `rand_systemrandom_normalvariate` | n/a | 0.0% (0/22) |
| `rand_systemrandom_randbytes` | n/a | 0.0% (0/25) |
| `rand_systemrandom_randint` | n/a | 0.0% (0/21) |
| `rand_systemrandom_random` | n/a | 0.0% (0/23) |
| `redirect_allowlist` | n/a | 0.0% (0/16) |
| `redirect_direct` | 0.0% (0/15) | 0.0% (0/11) |
| `redirect_leading_slash` | 0.0% (0/4) | 0.0% (0/4) |
| `redirect_target_map` | n/a | 0.0% (0/4) |
| `redirect_without_trailing_return` | 0.0% (0/7) | 0.0% (0/7) |
| `sqli_column_map` | n/a | 100.0% (9/9) |
| `sqli_int_cast` | n/a | 100.0% (10/10) |
| `sqli_numeric_quotes` | 100.0% (7/7) | 100.0% (4/4) |
| `sqli_parameterised` | n/a | 100.0% (24/24) |
| `sqli_quoted_literal` | n/a | 100.0% (10/10) |
| `sqli_string_format` | 100.0% (23/23) | 100.0% (13/13) |
| `ssrf_denylist` | 0.0% (0/2) | 0.0% (0/1) |
| `ssrf_exact_url` | n/a | 0.0% (0/4) |
| `ssrf_host_concat` | 0.0% (0/2) | 0.0% (0/1) |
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
| `ssti_flask_concat` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_jinja_fstring` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_jinja_template` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_raw_block` | 0.0% (0/2) | 0.0% (0/1) |
| `ssti_string_template` | n/a | 0.0% (0/4) |
| `trust_request_scope` | n/a | 0.0% (0/3) |
| `trust_session_history` | 0.0% (0/3) | 0.0% (0/1) |
| `trust_session_html` | 0.0% (0/3) | 0.0% (0/1) |
| `trust_session_key` | 0.0% (0/14) | 0.0% (0/17) |
| `trust_session_value` | 0.0% (0/13) | 0.0% (0/11) |
| `trust_theme_lookup` | n/a | 0.0% (0/3) |
| `xpath_elementpath_apos_replace` | n/a | 0.0% (0/18) |
| `xpath_elementpath_apostrophe_check` | n/a | 0.0% (0/16) |
| `xpath_elementpath_fstring` | 0.0% (0/12) | 0.0% (0/11) |
| `xpath_lxml_apos_replace` | n/a | 0.0% (0/18) |
| `xpath_lxml_apostrophe_check` | n/a | 0.0% (0/18) |
| `xpath_lxml_compiled` | 0.0% (0/8) | 0.0% (0/6) |
| `xpath_lxml_concat` | 0.0% (0/16) | 0.0% (0/9) |
| `xpath_lxml_fstring` | 0.0% (0/13) | 0.0% (0/6) |
| `xpath_lxml_join` | 0.0% (0/6) | 0.0% (0/8) |
| `xpath_lxml_stringio` | 0.0% (0/10) | 0.0% (0/6) |
| `xpath_lxml_variables` | n/a | 0.0% (0/34) |
| `xss_concat` | 0.0% (0/8) | 0.0% (0/16) |
| `xss_dict_format` | 0.0% (0/11) | 0.0% (0/6) |
| `xss_fstring` | 0.0% (0/15) | 0.0% (0/8) |
| `xss_header_value` | n/a | 0.0% (0/16) |
| `xss_percent_format` | 0.0% (0/11) | 0.0% (0/13) |
| `xss_str_format` | 0.0% (0/11) | 0.0% (0/9) |
| `xxe_default_parser` | n/a | 0.0% (0/19) |
| `xxe_elementtree` | n/a | 0.0% (0/10) |
| `xxe_external_entities_on` | 0.0% (0/26) | 0.0% (0/20) |
| `xxe_lxml_no_entities` | n/a | 0.0% (0/10) |
| `xxe_lxml_resolve_entities` | 0.0% (0/9) | 0.0% (0/4) |
