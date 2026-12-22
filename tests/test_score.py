"""verify/score.py: the counting and the choice of disagreements to review."""
from verify import score


def test_counts_splits_by_label_and_report():
    expected = {name: ('sqli', real, 89) for name, real in
                (('a', True), ('b', True), ('c', False), ('d', False))}
    flagged = {'a': True, 'b': False, 'c': True, 'd': False}
    assert score.counts(expected, expected, flagged) == (1, 1, 1, 1)


def test_sample_is_stable_balanced_and_leaves_out_case_657():
    rows = [('Bandit', 'main', category, f'BenchmarkTest{n:05d}', direction, '')
            for n, category, direction in
            ((n, ('sqli', 'xss', 'cmdi')[n % 3],
              ('false positive', 'false negative')[n % 2]) for n in range(600, 700))]
    chosen = score.sample(rows)
    assert chosen == score.sample(list(reversed(rows)))
    assert len(chosen) == score.PER_TOOL
    assert not any(row[3] == 'BenchmarkTest00657' for row in chosen)
    assert sum(row[4] == 'false positive' for row in chosen) == score.PER_TOOL // 2
    assert {row[2] for row in chosen} == {'sqli', 'xss', 'cmdi'}
