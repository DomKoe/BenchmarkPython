#!/bin/sh
# Run Bandit and Semgrep over the three suites and score them with BenchmarkUtils.
# Usage: verify/score.sh [output directory]. On demand; not part of CI.
# Tools run in containers without network access. Writes <output>/tools/ and
# <output>/tools/summary.md; docs/tool-results.md is written from the latter.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
out=${1:-"$root/verify/out"}
work="$out/tools"

# The only steps with network access: tools, rules and scorer are fetched here.
for image in bandit semgrep score; do
	docker build -q -t "benchmark-python-$image" -f "$root/verify/Dockerfile.$image" "$root" >/dev/null
done

rm -rf "$work"
for suite in main experimental fastapi; do
	case $suite in
		main) code=testcode ;;
		*) code=testcode_$suite ;;
	esac
	mkdir -p "$work/$suite/src" "$work/$suite/raw" "$work/$suite/results"
	cp -r "$root/$code" "$work/$suite/src/$code"
	find "$work/$suite/src" -name __pycache__ -prune -exec rm -rf {} +
done
cp "$root/expectedresults-0.4.csv" "$work/main/"
cp "$root/expectedresults-experimental-0.1.csv" "$work/experimental/"
cp "$root/expectedresults-fastapi-0.1.csv" "$work/fastapi/"

run() {
	docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
		--user "$(id -u):$(id -g)" --memory 4g --pids-limit 1024 -e HOME=/tmp \
		-v "$work:/work" "$@"
}

for suite in main experimental fastapi; do
	# Bandit exits 1 when it has findings; anything else is a failure.
	run -w "/work/$suite/src" benchmark-python-bandit sh -c '
		for format in sarif json; do
			status=0
			bandit -q -r . -f $format -o ../raw/bandit.$format || status=$?
			[ $status -le 1 ] || exit $status
		done'
	run -w "/work/$suite/src" benchmark-python-semgrep semgrep scan --config /rules/python \
		--metrics=off --disable-version-check --no-git-ignore --timeout 60 --quiet \
		--json -o ../raw/semgrep.json .
	cp "$work/$suite/raw/bandit.sarif" "$work/$suite/raw/semgrep.json" "$work/$suite/results/"
	expected=$(cd "$work/$suite" && echo expectedresults-*.csv)
	printf 'expectedresults: %s\nresultsfileordir: results\n' "$expected" > "$work/$suite/scoring.yaml"
	run -w "/work/$suite" benchmark-python-score \
		java -Djava.awt.headless=true -Dfile.encoding=UTF-8 -cp '/scorer/*' \
		org.owasp.benchmarkutils.score.BenchmarkScore -cf scoring.yaml > "$work/$suite/scorer.log" 2>&1
done

python3 -I "$root/verify/score.py" "$work"
