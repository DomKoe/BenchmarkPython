"""Every category of every suite has enough, varied and mixed cases (issues 23 and 63)."""
import collections
import functools

import pytest

from conftest import ROOT, expected_results
from generator.build import load_categories, manifest_path, results_name
from generator.model import load_components, load_manifest, meta

MIN_COMBINATIONS = 80
MIN_SINKS = 3
SHARE = (0.25, 0.60)
# the smaller suites: distinct combinations per category
OTHER_SUITES = {'experimental': 35, 'fastapi': 20}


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
CATEGORIES = sorted(set(load_categories()) - {'ssrf', 'ssti', 'nosqli', 'loginjection', 'csvi', 'zipslip'})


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


@functools.cache
def suite_categories(suite):
    release, cases = load_manifest(manifest_path(suite))
    results = expected_results(ROOT / results_name(release))
    found = collections.defaultdict(list)
    for case in cases:
        category, vulnerable, _ = results[case.name]
        found[category].append((case, vulnerable))
    return found


@pytest.mark.parametrize('suite', OTHER_SUITES)
def test_the_other_suites_are_balanced_too(suite):
    for category, cases in sorted(suite_categories(suite).items()):
        combinations = {(case.source, case.flow, case.sink) for case, _ in cases}
        share = sum(vulnerable for _, vulnerable in cases) / len(cases)
        assert len(combinations) >= OTHER_SUITES[suite], category
        assert SHARE[0] <= share <= SHARE[1], category
