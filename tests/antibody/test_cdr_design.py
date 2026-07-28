"""Unit tests for the pure masking logic of proteadesign.antibody.cdr_design.

Does NOT load AbLang2 (no network/GPU in CI) — that path is exercised
manually/locally; see docs/methodology.md, Phase 3.
"""

from __future__ import annotations

import pytest

from proteadesign.antibody.cdr_design import apply_mask, select_mask_positions
from proteadesign.antibody.framework import CDRSpan


def test_select_mask_positions_respects_fraction() -> None:
    span = CDRSpan(start=10, end=21)  # length 11
    positions = select_mask_positions(span, fraction_masked=0.5, seed=0)
    assert len(positions) == round(0.5 * 11)
    assert all(10 <= p < 21 for p in positions)


def test_select_mask_positions_full_fraction_covers_whole_span() -> None:
    span = CDRSpan(start=0, end=5)
    positions = select_mask_positions(span, fraction_masked=1.0, seed=0)
    assert positions == [0, 1, 2, 3, 4]


def test_select_mask_positions_is_reproducible_with_same_seed() -> None:
    span = CDRSpan(start=0, end=11)
    a = select_mask_positions(span, fraction_masked=0.6, seed=7)
    b = select_mask_positions(span, fraction_masked=0.6, seed=7)
    assert a == b


def test_select_mask_positions_rejects_invalid_fraction() -> None:
    span = CDRSpan(start=0, end=5)
    with pytest.raises(ValueError):
        select_mask_positions(span, fraction_masked=0.0, seed=0)
    with pytest.raises(ValueError):
        select_mask_positions(span, fraction_masked=1.5, seed=0)


def test_apply_mask_replaces_only_given_positions() -> None:
    result = apply_mask("ABCDE", [1, 3])
    assert result == "A*C*E"
