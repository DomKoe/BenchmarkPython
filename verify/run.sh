#!/bin/sh
# Probe every case in an isolated container. Usage: verify/run.sh [output directory]
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/verify/out"}
mkdir -p "$out"
chmod 777 "$out"
rm -f "$out/verification.json" "$out/verification-experimental.json" \
	"$out/verification-fastapi.json"
docker build -q -t benchmark-python-verify -f "$root/verify/Dockerfile" "$root" >/dev/null
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
	--user 65534:65534 --memory 2g --pids-limit 512 \
	-v "$root:/src:ro" -v "$out:/out" benchmark-python-verify \
	sh -c 'mkdir /tmp/work && cp -r /src/app.py /src/app_fastapi.py /src/helpers /src/testcode /src/testcode_experimental /src/testcode_fastapi /src/templates /src/testfiles /src/data /src/generator /src/verify /tmp/work/ && cd /tmp/work && python verify/probe.py'
# An exit inside a probed handler must not pass as a finished run.
test -s "$out/verification.json"
test -s "$out/verification-experimental.json"
test -s "$out/verification-fastapi.json"
