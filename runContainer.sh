#!/bin/sh
# Run the Benchmark, which is deliberately vulnerable, in a confined container
# that is reachable from this machine only. See "Run it safely" in README.md.
#   --fastapi  run the FastAPI application in the place of the Flask one
#   --offline  block every connection the application would open to the outside
set -eu

name=owasp-benchmark-python
fastapi= offline=
for option; do
	case $option in
		--fastapi) fastapi=yes ;;
		--offline) offline=yes ;;
		*) echo "usage: $0 [--fastapi] [--offline]" >&2; exit 2 ;;
	esac
done

cd "$(dirname "$0")"

# Older engines do not know the "isolated" gateway mode, which keeps the
# application away from services on this host.
if [ -n "$offline" ]; then
	server=$(docker version --format '{{.Server.Version}}')
	case ${server%%.*} in
		'' | *[!0-9]*) major=0 ;;
		*) major=${server%%.*} ;;
	esac
	if [ "$major" -lt 28 ]; then
		echo "--offline needs Docker Engine 28 or newer, found '$server'" >&2
		exit 1
	fi
fi

docker build -t "$name" .

# Only what was made here is removed.
networks= relay=
cleanup() {
	if [ -n "$relay" ]; then
		docker stop "$relay" >/dev/null || true
		docker rm "$relay" >/dev/null || true
	fi
	for network in $networks; do
		docker network rm "$network" >/dev/null || true
	done
}
trap cleanup EXIT
trap 'exit 129' HUP
trap 'exit 130' INT
trap 'exit 143' TERM

confine() {
	verb=$1
	shift
	docker "$verb" \
		--cap-drop ALL \
		--security-opt no-new-privileges \
		--memory-swap "$memory" \
		--memory "$memory" \
		"$@"
}

# Fails if the network exists, which also means another copy is running.
if [ -n "$offline" ]; then
	docker network create --internal \
		-o com.docker.network.bridge.gateway_mode_ipv4=isolated "$name-net"
	networks=$name-net
	docker network create "$name-front"
	networks="$networks $name-front"
	memory=128m
	confine create --name "$name-relay" \
		--network "$name-front" \
		-p 127.0.0.1:8443:8443 \
		--pids-limit 64 \
		"$name" python relay.py "$name"
	relay=$name-relay
	docker network connect "$name-net" "$relay"
	docker start "$relay" >/dev/null
else
	docker network create "$name-net"
	networks=$name-net
fi

# The image starts Flask; these are the arguments that change that.
set -- "$name"
if [ -n "$fastapi" ]; then
	set -- -e BENCHMARK_HOST=0.0.0.0 "$name" python app_fastapi.py
fi
if [ -n "$offline" ]; then
	set -- --sysctl net.ipv6.conf.all.disable_ipv6=1 "$@"
else
	set -- -p 127.0.0.1:8443:8443 "$@"
fi

echo "Serving https://127.0.0.1:8443/ - stop with Ctrl-C or: docker stop $name"
memory=1g
confine run --rm --init --name "$name" \
	--network "$name-net" \
	--pids-limit 256 \
	"$@"
