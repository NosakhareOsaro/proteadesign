"""Unit tests for proteadesign.antibody.framework."""

from __future__ import annotations

from proteadesign.antibody.framework import (
    CDR_H3,
    CDR_L3,
    HEAVY_CDR3_SPAN,
    HEAVY_CHAIN,
    LIGHT_CDR3_SPAN,
    LIGHT_CHAIN,
)


def test_heavy_cdr3_span_matches_cdr_h3_substring() -> None:
    assert HEAVY_CHAIN[HEAVY_CDR3_SPAN.start : HEAVY_CDR3_SPAN.end] == CDR_H3


def test_light_cdr3_span_matches_cdr_l3_substring() -> None:
    assert LIGHT_CHAIN[LIGHT_CDR3_SPAN.start : LIGHT_CDR3_SPAN.end] == CDR_L3


def test_cdr_h3_length_matches_literature_convention() -> None:
    assert len(CDR_H3) == 11


def test_cdr_l3_length_matches_literature_convention() -> None:
    assert len(CDR_L3) == 9
