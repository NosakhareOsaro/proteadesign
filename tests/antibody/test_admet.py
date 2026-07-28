"""Unit tests for the pure assembly logic of proteadesign.antibody.admet.

Does NOT require the `peptides` package installed (not in CI's dev
extras) — that path is exercised manually/locally.
"""

from __future__ import annotations

from proteadesign.antibody.admet import INSTABILITY_THRESHOLD, _build_descriptors


def test_build_descriptors_flags_unstable_above_threshold() -> None:
    result = _build_descriptors(
        sequence="AAAA",
        boman_index=1.0,
        instability_index=INSTABILITY_THRESHOLD + 1,
        aliphatic_index=50.0,
        hydrophobic_moment=0.3,
    )
    assert result.likely_unstable is True


def test_build_descriptors_not_flagged_below_threshold() -> None:
    result = _build_descriptors(
        sequence="AAAA",
        boman_index=1.0,
        instability_index=INSTABILITY_THRESHOLD - 1,
        aliphatic_index=50.0,
        hydrophobic_moment=0.3,
    )
    assert result.likely_unstable is False
