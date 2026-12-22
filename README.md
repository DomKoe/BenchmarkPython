# OWASP Benchmark for Python

> **This is an independent fork** of [OWASP Benchmark for Python](https://github.com/OWASP-Benchmark/BenchmarkPython).
> It is not an official OWASP release. It adds an open test case generator, built on the work of the OWASP Benchmark
> project and released under the same GPL-3.0 licence. See [ROADMAP.md](ROADMAP.md).

> **Warning:** the application is deliberately vulnerable. Run it only on your own machine or in an isolated container.

**Test cases are generated** from the components in `generator/`; see [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md) to add some.
The committed suite is version 0.4 (1,547 cases, `expectedresults-0.4.csv`). The first 1,230 cases form the baseline (`expectedresults-0.1.csv`).
From 0.3 a label also asks whether an attacker can deliver the attack; [docs/label-changes.md](docs/label-changes.md) lists every change.
Verification results: [docs/verification-results.md](docs/verification-results.md).

### Run it safely

The application is deliberately vulnerable: anyone who can reach it can run commands in it. With Docker installed, start it in a container:

```shell
./runContainer.sh
```

It serves `https://127.0.0.1:8443/` with a certificate made for that run. Stop it with Ctrl-C or `docker stop owasp-benchmark-python`; the container and its network are then removed, and the image stays. The application runs as an unprivileged user with the debugger off, all capabilities dropped, `no-new-privileges`, limits on memory and processes, no host mounts, and on a network of its own. The port is published on `127.0.0.1` only. Inside the container the application listens on `0.0.0.0`.

**What this does not isolate:**

* **Outbound connections are allowed.** Code run in the container can reach the internet, your local network, and services on this host that listen on more than loopback. To see whether the internet is reachable, run this while the Benchmark is up; it prints `200` if it is:

  ```shell
  docker exec owasp-benchmark-python python -c "import urllib.request; print(urllib.request.urlopen('https://example.com', timeout=5).status)"
  ```

  Blocking this takes a firewall rule on the host, or a machine without a network.
* **This machine can reach it.** That includes every local user, and any container using the host's network. Docker Engine older than 28.0.0 can also let hosts on the same network segment reach a port published on loopback.
* **It shares the host's kernel,** and the root filesystem of the container is not read-only. For a stronger boundary, run it in a virtual machine.

The SSRF cases of the experimental suite expect a backend that the container does not have. The FastAPI suite is not in the image.

### Experimental suite

A separate suite covers server-side request forgery (CWE 918), server-side template injection (CWE 1336) and NoSQL injection (CWE 943): 94 cases from 5001 in `testcode_experimental/`, with `expectedresults-experimental-0.1.csv`, `data/benchmark-crawler-experimental.xml` and `data/openapi-experimental.yaml`. The main results do not list these cases. The application serves them too; their index pages are `/benchmark/ssrf-Index.html`, `/benchmark/ssti-Index.html` and `/benchmark/nosqli-Index.html`. BenchmarkUtils needs a patch to score them: [docs/benchmarkutils](docs/benchmarkutils/README.md).

The SSRF cases' permitted destination is a backend on loopback that is not part of the application. Its port is 5000 unless `BENCHMARK_SERVICE_PORT` says otherwise; without one, a harmless request to these cases answers `Request failed`.

### FastAPI suite

The same kinds of flaw in a second framework: 297 cases from 10001 in `testcode_fastapi/`, in thirteen categories the BenchmarkUtils scorer already knows, with `expectedresults-fastapi-0.1.csv`, `data/benchmark-crawler-fastapi.xml` and `data/openapi-fastapi.yaml`. Score it on its own; the main results do not list these cases. It has its own application, `app_fastapi.py`; the Flask application does not serve it. No ASGI server is among the requirements, so install uvicorn, then run from the repository root:

```shell
pip install uvicorn
python app_fastapi.py
```

It serves `https://localhost:8443/benchmark/fastapi-sqli-Index.html` (and the other categories) on loopback only, with a certificate made for that run, so a browser warns about it. The Flask application uses the same port: run one at a time. `h11` is held at 0.14.0 because the `mitmproxy` in `requirements-tools.txt` allows no newer one; that version has a request smuggling flaw behind a proxy ([CVE-2025-43859](https://github.com/advisories/GHSA-vqfr-h8mv-ghfj)). `verify/run.sh` also uses it, under the uvicorn pinned in `verify/requirements.txt`, to serve the app on loopback inside a container without network access.

`verify/run.sh` checks the labels in process through Starlette's test client, and again against the app served by uvicorn on loopback inside its container.

Requires Python 3.12 or newer. `requirements.txt` holds what the application needs; `requirements-tools.txt` adds the analysis tools.
The OWASP Benchmark Project is a Python test suite designed to verify the speed and accuracy of vulnerability detection tools. It is a fully runnable open source web application that can be analyzed by any type of Application Security Testing (AST) tool, including SAST, DAST (like <a href="https://www.zaproxy.org/">ZAP</a>), and IAST tools. The intent is that all the vulnerabilities deliberately included in and scored by the Benchmark are actually exploitable so it's a fair test for any kind of application vulnerability detection tool.

The Benchmark project also includes scorecard generators for numerous open source and commercial AST tools, and the set of supported tools is growing all the time. This scoring capability is implemented in the BenchmarkUtils project, which is at: https://github.com/OWASP/BenchmarkUtils.

The project documentation is all on the OWASP site at the <a href="https://owasp.org/www-project-benchmark">OWASP Benchmark</a> project pages. Please refer to that site for all the project details.

This is a preliminary initial release we are calling v0.1. Over the next several months we plan to improve/upgrade this project to get to a full v1.0 release when we have sufficient vulnerability coverage implemented.

Note that all the releases that are available here: https://github.com/OWASP/BenchmarkPython/releases, are historical. The latest release is always available live by simply cloning or pulling the head of this repository (i.e., git pull).

Running Benchmark Itself:
* runContainer.sh - run it in a confined Docker container, accessible via local machine only (preferred, see "Run it safely")
* runBenchmark.sh - run the Benchmark Python Web Application (accessible via local machine only)
* runRemoteAccessibleBenchmark.sh - like the above but allows port 8443 to be accessible outside the machine the Python Benchmark is running on.

ACKNOWLEDGEMENTS:
The OWASP Benchmark project would like to thank the contributions of AppSecAI (https://www.appsecai.io) and their team members Theo Cartsonis and Jessica Salawu for doing the bulk of the development work to produce this first release of the Benchmark for Python test suite.
