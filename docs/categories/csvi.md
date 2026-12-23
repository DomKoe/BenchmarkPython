# CSV formula injection (`csvi`, CWE 1236)

Suites: Experimental (Flask).

The question is whether the client value can make a cell of a CSV export that a spreadsheet reads as a formula.

## Unsafe sinks

- The value is written with the `csv` module, which quotes separators only.
- Every field is quoted, which a spreadsheet ignores.
- Only values starting with `=` are marked as text.
- Only leading `=` characters are removed.

## Safe sinks

- A value starting with `=`, `+`, `-`, `@`, tab or CR gets an apostrophe in front.
- Every value gets an apostrophe in front.
- The cell starts with fixed text.
- Only letters and digits are accepted.

## Exceptions and limits

- Which characters start a formula depends on the spreadsheet. The verifier counts `=`, `+`, `-`, `@`, tab and CR.
- It is assumed that someone opens the export in a spreadsheet.

## The case around the sink

An unsafe sink does not by itself make a case vulnerable, and these pages do not give the label of a single case: see [how a case is labelled](../../README.md#how-a-case-is-labelled).
