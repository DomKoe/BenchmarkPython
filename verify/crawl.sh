#!/bin/sh
# Run the real BenchmarkUtils crawler against the apps in an isolated container.
# Usage: verify/crawl.sh [output directory]. On demand; not part of CI.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/verify/out"}
mkdir -p "$out"
rm -f "$out/crawler.json"
# The only step with network access: it fetches BenchmarkUtils and builds it.
docker build -q -t benchmark-python-crawl -f "$root/verify/Dockerfile.crawl" "$root" >/dev/null
status=0
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
	--user "$(id -u):$(id -g)" --memory 2g --pids-limit 512 -e HOME=/tmp \
	-v "$root:/src:ro" -v "$out:/out" benchmark-python-crawl \
	sh -c 'mkdir /tmp/work && cp -r /src/app.py /src/app_fastapi.py /src/helpers /src/testcode /src/testcode_experimental /src/testcode_fastapi /src/templates /src/testfiles /src/data /src/generator /src/verify /tmp/work/ && cd /tmp/work && python verify/crawl.py' \
	|| status=1
# An exit inside a probed handler must not pass as a finished run.
test -s "$out/crawler.json"
exit "$status"
