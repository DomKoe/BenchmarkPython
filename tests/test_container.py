"""Static checks of how runContainer.sh and the Dockerfile confine the application."""

import json
import re
import shlex
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def commands(name):
    """The words of each command line, comments dropped and continuations joined."""
    text = re.sub(r'\\\n', ' ', (ROOT / name).read_text())
    return [words for line in text.split('\n') if (words := shlex.split(line, comments=True))]


def docker_run():
    runs = [c for c in commands('runContainer.sh') if c[:2] == ['docker', 'run']]
    assert len(runs) == 1
    return runs[0]


def values(command, *flags):
    """The values given to a flag, as "--flag value" or "--flag=value"."""
    found = [value for word, value in zip(command, command[1:]) if word in flags]
    return found + [w.split('=', 1)[1] for w in command if w.split('=', 1)[0] in flags and '=' in w]


def test_every_port_is_published_on_loopback_only():
    command = docker_run()
    ports = values(command, '-p', '--publish')
    assert ports and all(port.startswith('127.0.0.1:') for port in ports)
    assert not any(w == '--publish-all' or (re.match(r'-[a-zA-Z]*[pP]', w) and w != '-p') for w in command)


def test_nothing_from_the_host_is_shared():
    command = docker_run()
    forbidden = ('--privileged', '--cap-add', '-v', '--volume', '--volumes-from', '--mount',
                 '--device', '--pid', '--ipc', '--userns', '--user', '-u')
    assert not [w for w in command if w.split('=', 1)[0] in forbidden or re.match(r'-v.', w)]


def test_privileges_and_resources_are_limited():
    command = docker_run()
    assert values(command, '--cap-drop') == ['ALL']
    assert values(command, '--security-opt') == ['no-new-privileges']
    assert values(command, '--memory')
    assert values(command, '--pids-limit')


def test_the_container_joins_only_a_network_of_its_own():
    network = values(docker_run(), '--network', '--net')
    assert len(network) == 1 and network[0] not in ('host', 'bridge', 'default')
    assert any(c[:3] == ['docker', 'network', 'create'] and network[0] in c
               for c in commands('runContainer.sh'))


def test_only_what_the_script_created_is_removed():
    words = [w for c in commands('runContainer.sh') for w in c]
    assert 'prune' not in words and '-f' not in words and '--force' not in words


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
