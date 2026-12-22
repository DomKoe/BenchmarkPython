#!/bin/sh
## WARNING: This script makes the Benchmark for Python web access accesible outside your machine. Be careful when doing this.

set -e

# ensure you are in the right directory when running this script
if [ $(basename $(pwd)) != $(basename $(git rev-parse --show-toplevel)) ]; then
	echo "Run this from the root directory of the Benchmark for Python."
	exit 1
fi

# ensure venv exists
if [ ! -d venv ]; then
	echo "Creating python venv..."
	python3 -m venv venv
fi


if [ -z "${VIRTUAL_ENV:-}" ]; then
. venv/bin/activate
ENTERED_VENV=y
fi

pip install -q -r requirements.txt

# TODO: Replace with a real WSGI server (whatever that means)
flask --app app.py run --port 8443 --cert=adhoc --host=0.0.0.0


if [ -n "${ENTERED_VENV:-}" ]; then
	deactivate
fi

