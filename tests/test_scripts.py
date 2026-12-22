import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = sorted(ROOT.glob('*.sh')) + sorted(ROOT.glob('scripts/*.sh'))
RUN_SCRIPTS = [path for path in SCRIPTS if path.name.startswith('run')]


def runs_under_sh(path):
    # A script without a shebang can be run by sh too.
    first = path.read_text().split('\n', 1)[0]
    return not (first.startswith('#!') and 'bash' in first)


SH_SCRIPTS = [path for path in SCRIPTS if runs_under_sh(path)]


def name(path):
    return str(path.relative_to(ROOT))


@pytest.mark.parametrize('script', RUN_SCRIPTS, ids=name)
def test_no_script_enables_the_debugger(script):
    assert '--debug' not in script.read_text()


@pytest.mark.parametrize('script', SH_SCRIPTS, ids=name)
def test_sh_scripts_use_no_bashisms(script):
    # "dash -n" only checks syntax, so these are searched for.
    found = re.findall(r'^\s*source\s.*|\[ -v .*|\bexit\s+-\d+',
                       script.read_text(), re.MULTILINE)
    assert found == []


@pytest.mark.skipif(shutil.which('dash') is None, reason='dash is not installed')
@pytest.mark.parametrize('script', SH_SCRIPTS, ids=name)
def test_sh_scripts_parse_with_dash(script):
    result = subprocess.run(['dash', '-n', str(script)], capture_output=True, text=True)
    assert result.returncode == 0, result.stderr
