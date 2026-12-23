#!/bin/sh
# Scan the main suite with Wapiti, a dynamic scanner, and score what it reports.
# Usage: verify/dast.sh [output directory]. On demand; not part of CI.
# The application and the scanner run in one container without network access,
# as a user without capabilities, with the repository mounted read-only.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/verify/out"}
mkdir -p "$out/dast"
out=$(cd "$out/dast" && pwd)
rm -f "$out"/*.json "$out"/*.log
# The only step with network access.
docker build -q -t benchmark-python-wapiti -f "$root/verify/Dockerfile.wapiti" "$root" >/dev/null
categories=$(sed -n 's/^BenchmarkTest[0-9]*,\([a-z]*\),.*/\1/p' "$root/expectedresults-0.4.csv" | sort -u)
docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
	--user "$(id -u):$(id -g)" --memory 4g --pids-limit 1024 -e HOME=/tmp \
	-v "$root:/src:ro" -v "$out:/out" benchmark-python-wapiti \
	sh /src/verify/dast-scan.sh $categories
python3 -I "$root/verify/dast.py" "$out" "$root/expectedresults-0.4.csv"
