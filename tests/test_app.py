from conftest import ROOT, expected_results


def test_every_expected_case_has_a_post_route(monkeypatch):
    monkeypatch.chdir(ROOT)
    from app import app

    routed = {rule.rule.rsplit('/', 1)[-1] for rule in app.url_map.iter_rules()
              if 'POST' in rule.methods}
    assert set(expected_results()) - routed == set()
