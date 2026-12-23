"""The workflow runs what it should, with actions pinned to a commit."""
import re

import yaml

from conftest import ROOT

WORKFLOWS = sorted((ROOT / '.github' / 'workflows').glob('*.yml'))


def steps(path):
    jobs = yaml.safe_load(path.read_text())['jobs'].values()
    return [step for job in jobs for step in job['steps']]


def test_every_action_is_pinned_to_a_commit():
    used = [step['uses'] for path in WORKFLOWS for step in steps(path) if 'uses' in step]
    assert used
    assert not [name for name in used if not re.fullmatch(r'[\w./-]+@[0-9a-f]{40}', name)]


def test_hand_written_code_is_linted_and_pins_are_audited():
    commands = ' '.join(step.get('run', '') for path in WORKFLOWS for step in steps(path))
    assert 'pyflakes' in commands and 'pip-audit' in commands
