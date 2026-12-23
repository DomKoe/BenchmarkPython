#!/bin/sh
# Runs inside the container of verify/dast.sh: start the application, then scan
# one category at a time, with every case page of the main suite as a start URL.
set -eu
mkdir /tmp/work
cp -r /src/app.py /src/helpers /src/testcode /src/testcode_experimental \
	/src/templates /src/testfiles /src/data /tmp/work/
cd /tmp/work
python app.py > /tmp/app.log 2>&1 &
sleep 4
base=http://127.0.0.1:5000/benchmark
# A dead application would read as a scan without findings: stop the run instead.
answers() {
	python -c 'import sys, urllib.request; urllib.request.urlopen(sys.argv[1], timeout=30)' \
		"$base/$1-Index.html"
}
for category in "$@"; do
	# a link holds no blank, so the list can be split on whitespace
	starts=$(grep -o "href='[^']*BenchmarkTest[^']*'" "templates/web/$category-Index.html" |
		cut -d"'" -f2 | sed "s#^#-s $base/#")
	/opt/wapiti/bin/wapiti $starts -u "$base/$category-Index.html" --scope domain -d 2 \
		-m sql,xss,exec,file,redirect,xxe,ldap,cookieflags --flush-session \
		--max-scan-time 900 --no-bugreport -f json -o "/out/$category.json" \
		> "/out/$category.log" 2>&1 || echo "$category: the scanner stopped, see $category.log"
	answers "$category"
	echo "scanned $category"
done
