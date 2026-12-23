NOTES = {
 'xxe_doctype_refused': ('With the check removed, an external entity is read.', 'A document that declares a DTD is refused before it is parsed.'),
 'xxe_system_keyword_refused': ('A PUBLIC entity gets past the check. A SYSTEM one is refused.', 'Only documents containing `SYSTEM` are refused.'),
 'xss_autoescaped_template': ('With the `safe` filter added, an attack works.', 'The value is passed to a template that escapes it.'),
 'xss_unquoted_attribute': ('A space starts an event handler. A script element is escaped.', '`html.escape` is applied to a value in an unquoted attribute.'),
}
