# Label changes

`expectedresults-0.1.csv` follows the **pattern** rule and is frozen: a case is
vulnerable when an unsafe sink receives a value the client controls. From 0.3 the
extended suite follows the **exploitability** rule, which also asks whether an
attacker can deliver the attack. The rule reads the component headers
(`generator/model.py`); no case is changed by number.

## Changed in 0.3: vulnerable to safe

| Case | Source | Reason |
|---|---|---|
| 01291 | `header_flag` | The victim's own request must carry a custom header |
| 01293 | `header_flag_helper` | As above |
| 01295 | `session_flag` | The victim's session is filled from the same kind of header |
| 01299 | `header_flag_string` | As above |

These cases drop the `Secure` flag of a cookie if the request contains the header
`BenchmarkTestNNNNN: 1`. Dropping the flag only harms the person who receives the
cookie, so the attacker has to make the victim's browser send that header. A
cross-site form or link cannot set a custom header, and a cross-site script needs
the server's permission (CORS), which the application does not give. The verifier
reports these cases as not verifiable, with this reason.

01297 reads the flag from an uploaded file and stays vulnerable: a cross-site
request can send a file.

## Reviewed and not changed

**Header names carrying a path or URL: 00610, 00612, 00613, 00615, 00618, 00619,
00620 (path traversal), 00654 and 00655 (open redirect).** It was expected that a
header name could not carry `/`. RFC 9110 does not allow it, but the server that
`runBenchmark.sh` starts accepts it. Sent over a raw connection, `../name`
reached a file outside `testfiles/`, and `//host` was returned as the redirect
location. The labels stay vulnerable and the verifier now confirms them. Limits:

- The server title-cases header names, so on a case-sensitive file system only
  files with a matching name can be reached. The verifier creates such a file.
- A proxy or server that enforces RFC 9110 would refuse these requests.
- Whether an attacker can make a victim send such a header is a separate question
  for the redirect cases. It is open, and also concerns other redirect and
  reflected XSS cases fed by headers or cookies.

**Header name into `pickle.loads`: 00657.** Header names lose their letter case,
which base64 data normally needs. Whether an attack can work around that was not
determined. The label stays vulnerable and the case stays not verifiable.
