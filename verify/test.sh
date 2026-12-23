#!/bin/sh
# Run all tests, including those that execute vulnerable handlers, in a
# container without network access. Usage: verify/test.sh [pytest arguments]
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
docker build -q -t benchmark-python-test -f "$root/verify/Dockerfile.test" "$root" >/dev/null
exec docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
	--user 65534:65534 --memory 2g --pids-limit 512 \
	-e HOME=/tmp -e BENCHMARK_RUN_VULNERABLE=1 \
	-v "$root:/src:ro" benchmark-python-test \
	sh -c 'mkdir /tmp/work && cd /src && tar -c --exclude=./venv --exclude=./.superpowers --exclude=./verify/out . | tar -x -C /tmp/work && cd /tmp/work && exec pytest -q -p no:cacheprovider "$@"' \
	test "$@"
