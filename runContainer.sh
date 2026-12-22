#!/bin/sh
# Run the Benchmark, which is deliberately vulnerable, in a confined container
# that is reachable from this machine only. See "Run it safely" in README.md.
set -eu

cd "$(dirname "$0")"

name=owasp-benchmark-python

docker build -t "$name" .
# Fails if the network exists, so that only a network made here is removed.
docker network create "$name-net"
trap 'docker network rm "$name-net"' EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

echo "Serving https://127.0.0.1:8443/ - stop with Ctrl-C or: docker stop $name"
docker run --rm --init --name "$name" \
	--network "$name-net" \
	-p 127.0.0.1:8443:8443 \
	--cap-drop ALL \
	--security-opt no-new-privileges \
	--memory 1g \
	--memory-swap 1g \
	--pids-limit 256 \
	"$name"
