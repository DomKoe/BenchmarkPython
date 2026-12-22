"""Smoke tests: the app must install, import every case, and serve."""

import importlib
from pathlib import Path

import app as benchmark_app


def test_every_benchmark_case_imports():
    """Importing app loads each testcode module; verify none were skipped."""
    case_files = sorted(
        p.stem
        for p in Path("testcode").glob("Benchmark*.py")
        if not p.name.startswith("__")
    )
    assert case_files, "no benchmark cases found under testcode/"
    assert sorted(benchmark_app.test_files) == [
        f"testcode.{name}.py" for name in case_files
    ]
    for name in case_files:
        assert importlib.import_module(f"testcode.{name}") is not None


def test_root_redirects_to_index():
    response = benchmark_app.app.test_client().get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/benchmark/Index.html")


def test_index_page_serves():
    response = benchmark_app.app.test_client().get("/benchmark/Index.html")
    assert response.status_code == 200
