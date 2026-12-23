"""Shipped sinks run in tests only when asked to; see conftest.py."""
import yaml

from conftest import ROOT, runs_a_shipped_sink
from generator.model import Case, Component, load_components


def case(sink):
    return Case(number=1, group='x-00', source='form', flow='assign', sink=sink, page='json_post')


def test_a_shipped_sink_is_recognised():
    assert runs_a_shipped_sink(case('cmdi_shell_string'), load_components())


def test_a_stand_in_is_not_taken_for_a_shipped_sink():
    class Recording:
        def get(self, kind, name):
            return Component(kind, name, {}, '')

    assert not runs_a_shipped_sink(case('cmdi_shell_string'), Recording())
    assert not runs_a_shipped_sink(case('k'), Recording())


def test_ci_opts_in_so_that_nothing_is_left_out_there():
    workflow = yaml.safe_load((ROOT / '.github' / 'workflows' / 'ci.yml').read_text())
    steps = [step for step in workflow['jobs']['test']['steps'] if step.get('run') == 'pytest -q']
    assert [step['env']['BENCHMARK_RUN_VULNERABLE'] for step in steps] == ['1']
