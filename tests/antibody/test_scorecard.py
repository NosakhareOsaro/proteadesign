"""Unit tests for the pure decision logic of proteadesign.antibody.scorecard.

Does NOT call ESM-2, AbLang2, IEDB, or peptides (no network/model in CI).
"""

from __future__ import annotations

from proteadesign.antibody.scorecard import decide_status


def test_decide_status_passes_when_no_cdr3_region_strong_binders() -> None:
    assert decide_status(num_strong_binders_cdr3_region=0) == "passed_filter"


def test_decide_status_fails_with_cdr3_region_strong_binders() -> None:
    assert decide_status(num_strong_binders_cdr3_region=1) == "filtered_out"
