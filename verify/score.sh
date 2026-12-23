#!/bin/sh
# Run Bandit, and on request Semgrep, over the three suites and score them with
# BenchmarkUtils. Usage: verify/score.sh [--semgrep] [output directory].
# On demand; not part of CI.
# --semgrep also runs Semgrep. Its rules have their own licence, the Semgrep
# Rules License v1.0 (https://semgrep.dev/legal/rules-license): check that it
# covers your use, and what you do with the results, before using the flag.
# Tools run in containers without network access. Writes <output>/tools/ and
# <output>/tools/summary.md.
set -eu
root=$(cd "$(dirname "$0")/.." && pwd)
semgrep=
if [ "${1:-}" = --semgrep ]; then
	semgrep=1
	shift
fi
case ${1:-} in
	-*) echo "usage: $0 [--semgrep] [output directory]" >&2; exit 2 ;;
esac
out=${1:-"$root/verify/out"}
mkdir -p "$out"
out=$(cd "$out" && pwd)
work="$out/tools"

# The only steps with network access: tools, rules and scorer are fetched here.
for image in bandit ${semgrep:+semgrep} score; do
	docker build -q -t "benchmark-python-$image" -f "$root/verify/Dockerfile.$image" "$root" >/dev/null
done

rm -rf "$work"
for suite in main experimental fastapi; do
	case $suite in
		main) code=testcode ;;
		*) code=testcode_$suite ;;
	esac
	mkdir -p "$work/$suite/src" "$work/$suite/raw" "$work/$suite/results" "$work/$suite/scorecard"
	cp -r "$root/$code" "$work/$suite/src/$code"
	find "$work/$suite/src" -name __pycache__ -prune -exec rm -rf {} +
done
cp "$root/expectedresults-0.4.csv" "$work/main/"
cp "$root/data/case-metadata.csv" "$work/main/metadata.csv"
cp "$root/data/case-metadata-experimental.csv" "$work/experimental/metadata.csv"
cp "$root/data/case-metadata-fastapi.csv" "$work/fastapi/metadata.csv"
cp "$root/expectedresults-experimental-0.1.csv" "$work/experimental/"
cp "$root/expectedresults-fastapi-0.1.csv" "$work/fastapi/"

run() {
	docker run --rm --network none --cap-drop ALL --security-opt no-new-privileges \
		--user "$(id -u):$(id -g)" --memory 4g --pids-limit 1024 -e HOME=/tmp "$@"
}

# Inputs are mounted read-only; each step can write to its output directory only.
scan() {
	run -v "$work/$suite/src:/work/src:ro" -v "$work/$suite/raw:/work/raw" -w /work/src "$@"
}

for suite in main experimental fastapi; do
	# Bandit exits 1 when it has findings; anything else is a failure.
	scan benchmark-python-bandit sh -c '
		for format in sarif json; do
			status=0
			bandit -q -r . -f $format -o ../raw/bandit.$format || status=$?
			[ $status -le 1 ] || exit $status
		done'
	cp "$work/$suite/raw/bandit.sarif" "$work/$suite/results/"
	if [ -n "$semgrep" ]; then
		scan benchmark-python-semgrep semgrep scan --config /rules/python \
			--metrics=off --disable-version-check --no-git-ignore --timeout 60 --quiet \
			--json -o ../raw/semgrep.json .
		cp "$work/$suite/raw/semgrep.json" "$work/$suite/results/"
	fi
	expected=$(cd "$work/$suite" && echo expectedresults-*.csv)
	printf 'expectedresults: %s\nresultsfileordir: results\n' "$expected" > "$work/$suite/scoring.yaml"
	run -v "$work/$suite/scoring.yaml:/work/scoring.yaml:ro" \
		-v "$work/$suite/$expected:/work/$expected:ro" \
		-v "$work/$suite/results:/work/results:ro" \
		-v "$work/$suite/scorecard:/work/scorecard" -w /work benchmark-python-score \
		java -Djava.awt.headless=true -Dfile.encoding=UTF-8 -cp '/scorer/*' \
		org.owasp.benchmarkutils.score.BenchmarkScore -cf scoring.yaml > "$work/$suite/scorer.log" 2>&1
done

python3 -I "$root/verify/score.py" "$work"
