"""Every category of the main suite has enough, varied and mixed cases (issue 23)."""
import collections
import functools

import pytest

from conftest import expected_results
from generator.build import load_categories, manifest_path
from generator.model import load_components, load_manifest, meta

MIN_COMBINATIONS = 60
MIN_SINKS = 3
SHARE = (0.25, 0.60)


@functools.cache
def by_category():
    library = load_components()
    results = expected_results()
    found = collections.defaultdict(list)
    for case in load_manifest(manifest_path('extended'))[1]:
        category, vulnerable, _ = results[case.name]
        safety = meta(library, 'sinks', case.sink, 'exploitability')['safety']
        found[category].append((case, vulnerable, safety))
    return found


# The experimental categories are a suite of their own.
CATEGORIES = sorted(set(load_categories()) - {'ssrf', 'ssti', 'nosqli'})


def test_every_category_of_the_main_suite_is_measured():
    assert sorted(by_category()) == CATEGORIES


@pytest.mark.parametrize('category', CATEGORIES)
def test_enough_distinct_combinations(category):
    combinations = {(case.source, case.flow, case.sink) for case, _, _ in by_category()[category]}
    assert len(combinations) >= MIN_COMBINATIONS


@pytest.mark.parametrize('category', CATEGORIES)
def test_enough_sinks_of_both_kinds(category):
    safety = {case.sink: safety for case, _, safety in by_category()[category]}
    assert len(safety) >= MIN_SINKS
    assert set(safety.values()) == {'safe', 'unsafe'}


@pytest.mark.parametrize('category', CATEGORIES)
def test_vulnerable_share(category):
    cases = by_category()[category]
    share = sum(vulnerable for _, vulnerable, _ in cases) / len(cases)
    assert SHARE[0] <= share <= SHARE[1]
