NOTES = {
 'cookie_simplecookie_secure': ('The header is checked for the attribute in every case.', 'The header is built with `http.cookies` and has `Secure` set.'),
 'cookie_secure_omitted': ('No `Secure` attribute is sent.', '`set_cookie` is called without `secure`, which leaves the flag out.'),
 'rand_uuid4': ('No function of `random` is called.', '`uuid.uuid4` draws from the operating system.'),
 'rand_random_choices': ('The verifier watches `random.choices`.', 'A token is drawn with `random.choices`.'),
 'trust_allowlisted_value': ('With the check removed, an attack reaches the session.', 'The value is stored only if it is one of two fixed words.'),
 'trust_session_update': ('The value reaches the session.', '`session.update` stores the value inside a dictionary.'),
 'xpath_lxml_int_cast': ('With the text used as it is, an attack works.', 'The value is converted to a whole number before it enters the query.'),
 'xpath_lxml_double_quotes_removed': ('A single quote still ends the literal.', 'Double quotes are removed from a value placed in single quotes.'),
}
