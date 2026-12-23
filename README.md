# OWASP Benchmark for Python

> **This is an independent fork** of [OWASP Benchmark for Python](https://github.com/OWASP-Benchmark/BenchmarkPython).
> It is not an official OWASP release. It adds an open test case generator, built on the work of the OWASP Benchmark
> project and released under the same GPL-3.0 licence. See [ROADMAP.md](ROADMAP.md).

> **Warning:** the application is deliberately vulnerable. Run it only on your own machine or in an isolated container.

The benchmark is a Python web application made of many small test cases, each labelled as vulnerable or not, for measuring what security scanners (SAST, DAST, IAST) find and what they wrongly report. The cases are generated from the components in `generator/`; see [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) to add some. The upstream project, its releases and its documentation are at [OWASP Benchmark for Python](https://github.com/OWASP-Benchmark/BenchmarkPython) and on the [OWASP Benchmark](https://owasp.org/www-project-benchmark) pages. This fork has its own version numbers.

## Suites

| Suite | Version | Cases (vulnerable / not) | Numbers | Code | Expected results |
|---|---|---|---|---|---|
| Main (Flask) | 0.5 | 1,781 (657 / 1,124) | 1–1781 | `testcode/` | `expectedresults-0.5.csv` |
| Experimental (Flask) | 0.1 | 241 (89 / 152) | 5001–5241 | `testcode_experimental/` | `expectedresults-experimental-0.1.csv` |
| FastAPI | 0.2 | 356 (146 / 210) | 10001–10356 | `testcode_fastapi/` | `expectedresults-fastapi-0.2.csv` |

The first 1,230 cases of the main suite are the baseline, with its own labels in `expectedresults-0.1.csv` (452 / 778). Score the file that matches what you scanned.

## Categories

What is safe, what is not and why:

| Category | CWE | Main | Experimental | FastAPI |
|---|---|---|---|---|
| [Command injection](docs/categories/cmdi.md) (`cmdi`) | 78 | yes |  | yes |
| [Code injection](docs/categories/codeinj.md) (`codeinj`) | 94 | yes |  | yes |
| [Insecure deserialization](docs/categories/deserialization.md) (`deserialization`) | 502 | yes |  | yes |
| [Weak hashing](docs/categories/hash.md) (`hash`) | 328 | yes |  | yes |
| [LDAP injection](docs/categories/ldapi.md) (`ldapi`) | 90 | yes |  | yes |
| [Path traversal](docs/categories/pathtraver.md) (`pathtraver`) | 22 | yes |  | yes |
| [Open redirect](docs/categories/redirect.md) (`redirect`) | 601 | yes |  | yes |
| [Insecure cookie](docs/categories/securecookie.md) (`securecookie`) | 614 | yes |  | yes |
| [SQL injection](docs/categories/sqli.md) (`sqli`) | 89 | yes |  | yes |
| [Trust boundary violation](docs/categories/trustbound.md) (`trustbound`) | 501 | yes |  |  |
| [Weak randomness](docs/categories/weakrand.md) (`weakrand`) | 330 | yes |  | yes |
| [XPath injection](docs/categories/xpathi.md) (`xpathi`) | 643 | yes |  | yes |
| [Cross-site scripting](docs/categories/xss.md) (`xss`) | 79 | yes |  | yes |
| [XML external entities](docs/categories/xxe.md) (`xxe`) | 611 | yes |  | yes |
| [NoSQL injection](docs/categories/nosqli.md) (`nosqli`) | 943 |  | yes |  |
| [Log injection](docs/categories/loginjection.md) (`loginjection`) | 117 |  | yes |  |
| [CSV formula injection](docs/categories/csvi.md) (`csvi`) | 1236 |  | yes |  |
| [Archive path traversal](docs/categories/zipslip.md) (`zipslip`) | 22 |  | yes |  |
| [Server-side request forgery](docs/categories/ssrf.md) (`ssrf`) | 918 |  | yes |  |
| [Server-side template injection](docs/categories/ssti.md) (`ssti`) | 1336 |  | yes |  |

## How a case is labelled

Which components built each case is listed in `data/case-metadata*.csv`, one file per suite. A case takes a value from a *source* (form field, header, upload and so on), moves it through a *flow* and hands it to a *sink*. The label is derived from these components, never written by hand. It is about the case's own category only.

A case is vulnerable when the sink is unsafe, the client controls the value, the flow keeps it, and no transformation on the way makes the sink harmless. From main suite 0.3, and in the other two suites, the attacker must also be able to deliver the attack: the characters or structure it needs must arrive, and where it only harms the sender, another site must be able to make a victim send it. In `hash`, `weakrand` and the cookies with a fixed flag, the sink alone decides. The baseline 0.1 follows the simpler rule without the delivery conditions. [docs/label-changes.md](docs/label-changes.md) lists the differences; [docs/component-review.md](docs/component-review.md) reviews each component.

## Verification and its limits

`verify/run.sh` (needs Docker) probes the cases in a container without network access. The committed report, [docs/verification-results.md](docs/verification-results.md), has no contradicted label: main suite 1,754 confirmed and 27 not verifiable, experimental 241 confirmed, FastAPI 354 confirmed. Read these with the following in mind:

* **The probes are finite.** A safe case that is confirmed withstood the listed values; that does not show that no other attack exists. Some safe cases are confirmed only by observing what the sink receives. Browser and crawler behaviour is modelled, and NoSQL is probed against `mongomock`.
* **XSS and redirects must be deliverable from another site.** A case fed by a header, a cookie, a session or a JSON body is labelled safe, although a flaw elsewhere (such as a permissive CORS policy) could make it exploitable. A browser percent-encodes markup in the `Referer`, so it counts for redirects only.
* **[Case 657](https://github.com/DomKoe/BenchmarkPython/issues/32) is undetermined.** It is labelled vulnerable, but no label for it is established.
* **Sessions are taken to be unforgeable.** Some safe labels rest on session values that only the server sets. `app.py` makes a new `app.secret_key` at every start, so a session cookie does not survive a restart.
* **Crawlers do not reach every case.** The BenchmarkUtils crawler cannot send file uploads ([issue 28](https://github.com/DomKoe/BenchmarkPython/issues/28)); see [docs/crawler-results.md](docs/crawler-results.md).

[docs/tool-results.md](docs/tool-results.md) has results for one static analysis tool, Bandit. Semgrep results are not included.

## Setup

Requires Python 3.12 or newer. `requirements.txt` holds what the application needs. `requirements-tools.txt` holds the analysis tools: install it in a virtual environment of its own, because it needs an older `h11`.

To check that the committed files match the generator, and to run the tests:

```shell
pip install -r requirements-dev.txt
python -m generator.generate --check
pytest
```

## Running the Benchmark

* `runContainer.sh`: run it in a confined Docker container, accessible from the local machine only (preferred, see "Run it safely").
* `runBenchmark.sh`: run the Flask application directly on your machine, listening on the local machine only. Anything that can reach it can run commands as you.
* `runRemoteAccessibleBenchmark.sh`: like the above, but port 8443 is reachable from other machines. Anyone who can reach it can run commands on your machine.

`runCrawler.sh` and `createScorecards.sh` run the crawler and the scorecard generator of [BenchmarkUtils](https://github.com/OWASP/BenchmarkUtils) for the main suite; both need its Maven plugin installed.

## Run it safely

The application is deliberately vulnerable: anyone who can reach it can run commands in it. With Docker installed, start it in a container:

```shell
./runContainer.sh
```

It serves `https://127.0.0.1:8443/` with a certificate made for that run. Stop it with Ctrl-C or `docker stop owasp-benchmark-python`; the container and its network are then removed, and the image stays. The application runs as an unprivileged user with the debugger off, all capabilities dropped, `no-new-privileges`, limits on memory and processes, no host mounts, and on a network of its own. The port is published on `127.0.0.1` only. Inside the container the application listens on `0.0.0.0`.

Two options change what runs, and can be combined:

* `--fastapi` serves the FastAPI application in the place of the Flask one.
* `--offline` blocks every connection the application would open to the internet, your local network or this host. It needs Docker Engine 28 or newer. The application then sits on an internal network with no address on the host, and a second container forwards the port to it.

**What this does not isolate:**

* **Outbound connections are allowed without `--offline`.** Code run in the container can reach the internet, your local network, and services on this host that listen on more than loopback. To see whether the internet is reachable, run this while the Benchmark is up; it prints `200` if it is, and fails with `--offline`:

  ```shell
  docker exec owasp-benchmark-python python -c "import urllib.request; print(urllib.request.urlopen('https://example.com', timeout=5).status)"
  ```

* **This machine can reach it.** That includes every local user, and any container using the host's network. Docker Engine older than 28.0.0 can also let hosts on the same network segment reach a port published on loopback.
* **It shares the host's kernel,** and the root filesystem of the container is not read-only. For a stronger boundary, run it in a virtual machine.

The SSRF cases of the experimental suite expect a backend that the container does not have. The FastAPI suite is not in the image.

## Experimental suite

A separate suite covers server-side request forgery (CWE 918), server-side template injection (CWE 1336), NoSQL injection (CWE 943), log injection (CWE 117), CSV formula injection (CWE 1236) and archive path traversal (CWE 22): 241 cases from 5001 in `testcode_experimental/`, with `expectedresults-experimental-0.1.csv`, `data/benchmark-crawler-experimental.xml` and `data/openapi-experimental.yaml`. The main results do not list these cases. The application serves them too; their index pages are `/benchmark/ssrf-Index.html`, `/benchmark/ssti-Index.html`, `/benchmark/nosqli-Index.html`, `/benchmark/loginjection-Index.html`, `/benchmark/csvi-Index.html` and `/benchmark/zipslip-Index.html`. BenchmarkUtils needs a patch to score them: [docs/benchmarkutils](docs/benchmarkutils/README.md).

The SSRF cases' permitted destination is a backend on loopback that is not part of the application. Its port is 5000 unless `BENCHMARK_SERVICE_PORT` says otherwise; without one, a harmless request to these cases answers `Request failed`.

## FastAPI suite

The same kinds of flaw in a second framework: 356 cases from 10001 in `testcode_fastapi/`, in thirteen categories the BenchmarkUtils scorer already knows, with `expectedresults-fastapi-0.2.csv`, `data/benchmark-crawler-fastapi.xml` and `data/openapi-fastapi.yaml`. Score it on its own; the main results do not list these cases. It has its own application, `app_fastapi.py`; the Flask application does not serve it. With `requirements.txt` installed, run it from the repository root (or in a container with `./runContainer.sh --fastapi`):

```shell
python app_fastapi.py
```

It serves `https://localhost:8443/benchmark/fastapi-sqli-Index.html` (and the other categories) on loopback only, with a certificate made for that run, so a browser warns about it. The Flask application uses the same port: run one at a time. `verify/run.sh` also serves it with the pinned uvicorn, on loopback inside a container without network access.

`verify/run.sh` checks the labels in process through Starlette's test client, and again against the app served by uvicorn on loopback inside its container.

## Licence

GPL-3.0, see [LICENSE](LICENSE).

ACKNOWLEDGEMENTS:
The OWASP Benchmark project would like to thank the contributions of AppSecAI (https://www.appsecai.io) and their team members Theo Cartsonis and Jessica Salawu for doing the bulk of the development work to produce this first release of the Benchmark for Python test suite.
