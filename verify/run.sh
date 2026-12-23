#!/bin/sh
# Probe every case in an isolated container. Usage: verify/run.sh [output directory]
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/verify/out"}
mkdir -p "$out"
for report in "$out/verification" "$out/verification-http"; do
	rm -f "$report.json" "$report-experimental.json" "$report-fastapi.json"
done
docker build -q -t benchmark-python-verify -f "$root/verify/Dockerfile" "$root" >/dev/null
# Each mode runs in a fresh container, so that nothing carries over between them.
probe() {
	docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
		--user "$(id -u):$(id -g)" --memory 2g --pids-limit 512 -e HOME=/tmp \
		-v "$root:/src:ro" -v "$out:/out" benchmark-python-verify \
		sh -c 'mkdir /tmp/work && cp -r /src/app.py /src/app_fastapi.py /src/helpers /src/testcode /src/testcode_experimental /src/testcode_fastapi /src/templates /src/testfiles /src/data /src/generator /src/verify /tmp/work/ && cd /tmp/work && python verify/probe.py "$@"' \
		probe "$@"
}
status=0
probe || status=1
# Over HTTP, compared with the reports just written; run even if the first failed.
probe --http || status=1
# An exit inside a probed handler must not pass as a finished run.
for report in "$out/verification" "$out/verification-http"; do
	test -s "$report.json"
	test -s "$report-experimental.json"
	test -s "$report-fastapi.json"
done
exit "$status"
