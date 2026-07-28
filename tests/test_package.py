"""Smoke test: the package imports and exposes a version."""

import proteadesign


def test_version_is_set() -> None:
    assert proteadesign.__version__ == "0.1.0"
