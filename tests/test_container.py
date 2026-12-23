"""How runContainer.sh and the Dockerfile confine the application.

The script is run against a stand-in for docker that records each call.
"""

import json
import os
import re
import shlex
import stat
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
APP = 'owasp-benchmark-python'
MODES = [[], ['--fastapi'], ['--offline'], ['--fastapi', '--offline']]

STUB = r'''#!/bin/sh
printf '%s\037' "$@" >>"$CALLS"
printf '\036' >>"$CALLS"
[ "$1" = version ] && echo "$SERVER"
case " $* " in *"$FAIL"*) exit 1 ;; esac
exit 0
'''


def run(tmp_path, options, server='29.1.3', fail='nothing fails'):
    """(exit status, the arguments of each docker call)."""
    stub = tmp_path / 'docker'
    stub.write_text(STUB)
    stub.chmod(stub.stat().st_mode | stat.S_IXUSR)
    calls = tmp_path / 'calls'
    calls.write_text('')
    result = subprocess.run(
        ['sh', str(ROOT / 'runContainer.sh'), *options], capture_output=True,
        env={'PATH': f'{tmp_path}{os.pathsep}{os.environ["PATH"]}', 'CALLS': str(calls),
             'SERVER': server, 'FAIL': fail})
    return result.returncode, [record.split('\037')[:-1]
                               for record in calls.read_text().split('\036')[:-1]]


def containers(calls):
    return [call for call in calls if call[0] in ('run', 'create')]


def values(command, *flags):
    """The values given to a flag, as "--flag value" or "--flag=value"."""
    found = [value for word, value in zip(command, command[1:]) if word in flags]
    return found + [w.split('=', 1)[1] for w in command if w.split('=', 1)[0] in flags and '=' in w]


def options_of(command):
    """The arguments that docker reads: those before the image."""
    image = next(i for i, word in enumerate(command)
                 if word == APP and command[i - 1] != '--name')
    return command[:image]


def app_of(calls):
    found = [c for c in containers(calls) if values(c, '--name') == [APP]]
    assert len(found) == 1
    return found[0]


@pytest.mark.parametrize('options', MODES, ids=str)
def test_every_port_is_published_once_and_on_loopback_only(tmp_path, options):
    status, calls = run(tmp_path, options)
    assert status == 0
    ports = [p for c in containers(calls) for p in values(c, '-p', '--publish')]
    assert ports == ['127.0.0.1:8443:8443']
    assert not any('--publish-all' in c or '-P' in c for c in containers(calls))


@pytest.mark.parametrize('options', MODES, ids=str)
def test_every_container_is_confined(tmp_path, options):
    forbidden = ('--privileged', '--cap-add', '-v', '--volume', '--volumes-from', '--mount',
                 '--device', '--pid', '--ipc', '--userns', '--user', '-u')
    found = containers(run(tmp_path, options)[1])
    assert found
    for command in map(options_of, found):
        assert not [w for w in command if w.split('=', 1)[0] in forbidden or re.match(r'-v.', w)]
        assert values(command, '--cap-drop') == ['ALL']
        assert values(command, '--security-opt') == ['no-new-privileges']
        assert values(command, '--memory') and values(command, '--pids-limit')
        network = values(command, '--network', '--net')
        assert len(network) == 1 and network[0].startswith(APP + '-')


@pytest.mark.parametrize('options', MODES, ids=str)
def test_only_what_the_script_created_is_removed(tmp_path, options):
    calls = run(tmp_path, options)[1]
    made = [c[-1] for c in calls if c[:2] == ['network', 'create']]
    gone = [c[-1] for c in calls if c[:2] == ['network', 'rm']]
    assert made and sorted(made) == sorted(gone)
    assert not any(w in ('prune', '-f', '--force') for c in calls for w in c)


def test_nothing_is_removed_when_the_network_already_exists(tmp_path):
    status, calls = run(tmp_path, [], fail='network create')
    assert status != 0 and not containers(calls)
    assert not [c for c in calls if c[0] in ('stop', 'rm') or c[:2] == ['network', 'rm']]


def test_offline_the_application_has_no_way_out(tmp_path):
    calls = run(tmp_path, ['--offline'])[1]
    app = app_of(calls)
    [network] = values(app, '--network')
    [create] = [c for c in calls if c[:2] == ['network', 'create'] and c[-1] == network]
    assert '--internal' in create
    assert 'com.docker.network.bridge.gateway_mode_ipv4=isolated' in values(create, '-o', '--opt')
    assert values(app, '--sysctl') == ['net.ipv6.conf.all.disable_ipv6=1']
    assert not values(app, '-p', '--publish')
    assert not [c for c in calls if c[:2] == ['network', 'connect'] and c[-1] == APP]


def test_offline_a_relay_publishes_the_port(tmp_path):
    calls = run(tmp_path, ['--offline'])[1]
    [relay] = [c for c in containers(calls) if values(c, '--name') == [APP + '-relay']]
    assert relay[0] == 'create' and relay[-3:] == ['python', 'relay.py', APP]
    assert values(relay, '-p') == ['127.0.0.1:8443:8443']
    assert ['network', 'connect', APP + '-net', APP + '-relay'] in calls
    assert ['stop', APP + '-relay'] in calls and ['rm', APP + '-relay'] in calls


def test_a_relay_that_was_not_created_is_left_alone(tmp_path):
    status, calls = run(tmp_path, ['--offline'], fail='create --cap-drop')
    assert status != 0
    assert not [c for c in calls if c[0] in ('stop', 'rm')]


@pytest.mark.parametrize('server', ['27.5.1', '', 'unknown'])
def test_offline_needs_a_docker_engine_that_can_isolate(tmp_path, server):
    status, calls = run(tmp_path, ['--offline'], server=server)
    assert status != 0 and not containers(calls)
    assert not [c for c in calls if c[:2] == ['network', 'create']]


def test_an_unknown_option_starts_nothing(tmp_path):
    status, calls = run(tmp_path, ['--ofline'])
    assert status == 2 and calls == []


def test_fastapi_is_served_in_the_place_of_flask(tmp_path):
    app = app_of(run(tmp_path, ['--fastapi'])[1])
    assert app[-2:] == ['python', 'app_fastapi.py']
    assert values(app, '-e', '--env') == ['BENCHMARK_HOST=0.0.0.0']
    assert app_of(run(tmp_path, [])[1])[-1] == APP


def commands(name):
    """The words of each command line, comments dropped and continuations joined."""
    text = re.sub(r'\\\n', ' ', (ROOT / name).read_text())
    return [words for line in text.split('\n') if (words := shlex.split(line, comments=True))]


def test_the_image_does_not_run_as_root():
    users = [c[1] for c in commands('Dockerfile') if c[0] == 'USER']
    assert users and users[-1].split(':')[0] not in ('root', '0')


def test_the_image_starts_the_application_without_the_debugger():
    text = (ROOT / 'Dockerfile').read_text()
    assert '--debug' not in text and 'FLASK_DEBUG' not in text
    start = [line for line in text.split('\n') if line.startswith('CMD ')]
    assert len(start) == 1
    assert '--port=8443' in json.loads(start[0][4:])


def test_the_build_context_is_an_allow_list():
    lines = [line for line in (ROOT / 'Dockerfile.dockerignore').read_text().split('\n')
             if line and not line.startswith('#')]
    assert lines[0] == '*'


def test_the_image_holds_only_what_the_allow_list_names():
    # The legacy builder ignores Dockerfile.dockerignore, so COPY names each path too.
    copied = {path.rstrip('/') for c in commands('Dockerfile') if c[0] == 'COPY' for path in c[1:-1]}
    allowed = {line[1:] for line in (ROOT / 'Dockerfile.dockerignore').read_text().split('\n')
               if line.startswith('!')}
    assert copied == allowed
