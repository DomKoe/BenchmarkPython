# Scoring the experimental suite

The experimental suite has three categories that BenchmarkUtils, the scorer,
does not define: `ssrf` (CWE 918), `ssti` (CWE 1336), `nosqli` (CWE 943) `loginjection` (CWE 117), `csvi` (CWE 1236) and `zipslip` (CWE 22).
An unknown category id stops the score calculation, so these cases are kept in
their own expected results file, `expectedresults-experimental-0.1.csv`.

`categories.patch` adds the three definitions. It was made against
[BenchmarkUtils](https://github.com/OWASP-Benchmark/BenchmarkUtils) commit
`347a6689dcdd784397ca862a25b6b10fe1c37947`. It is not part of BenchmarkUtils and
has not been sent there.

```sh
git clone https://github.com/OWASP-Benchmark/BenchmarkUtils
cd BenchmarkUtils
git checkout 347a6689dcdd784397ca862a25b6b10fe1c37947
git apply --check /path/to/BenchmarkPython/docs/benchmarkutils/categories.patch
git apply /path/to/BenchmarkPython/docs/benchmarkutils/categories.patch
```

Then build BenchmarkUtils as its own instructions describe, and point
`scoringconfigfile.yaml` at the experimental results file to score results for
this suite.

`verify/score.sh` does this in a container: it builds BenchmarkUtils at the commit
above with the patch and runs it on all three suites. The Bandit results are
in [tool-results.md](../tool-results.md).

To check the patch against a clone you already have:

```sh
BENCHMARKUTILS_DIR=/path/to/BenchmarkUtils venv/bin/pytest -q tests/test_benchmarkutils.py
```
