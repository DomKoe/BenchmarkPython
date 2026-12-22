# Attack the safe labels (B1, issue 43)

A safe case is contradicted if any listed attack works. One failing probe shows little.

1. **Oracles.** Redirect targets are resolved as a browser resolves them; XSS
   counts any live script or handler, not one spelling; header values the server
   would refuse are not sent.
2. **Errors.** An attack that ends in a server error confirms nothing unless the
   source or flow raised before the sink, the sink receives no client data, or
   the sink declares that error (`raises:`). Otherwise: not verifiable.
3. **Attack lists** per category in `generator/categories.yaml`: at least six
   `attacks`, plus `shapes` (non-strings and other values with no unsafe
   counterpart), and `attacks_by_check` for sinks observed another way. XXE uses
   a real DTD, `helpers/resources/xxe.dtd`.
4. **Witnesses.** Every attack must succeed against an unsafe sink or a small
   unsafe counterpart in `verify/witnesses/`; the verify run fails otherwise.
5. **Arrival.** For safe cases with a value-preserving flow, a test checks that
   several attacks come out of the flow unchanged.
6. Run, triage each contradiction by hand, correct headers through
   `exploitability:`, record in `docs/label-changes.md`, bump only the versions of
   suites whose labels change.

Case 657 is left out: it stops at the existing header-name check before any
attack is sent.
