"""Unit tests for proteadesign.generative.developability — pure sequence math, no external tools."""

from __future__ import annotations

import pytest

from proteadesign.generative.developability import (
    aggregation_propensity,
    gravy_hydrophobicity,
    net_charge_ph,
)


def test_net_charge_single_alanine_is_slightly_negative_from_termini() -> None:
    # No ionizable side chain; N-term (~+0.94) and C-term (~-1.00) at pH 7.4
    # leave a small net negative charge.
    charge = net_charge_ph("A", ph=7.4)
    assert charge == pytest.approx(-0.0592, abs=1e-3)


def test_net_charge_lysines_more_positive_than_aspartates() -> None:
    assert net_charge_ph("KKKK", ph=7.4) > net_charge_ph("DDDD", ph=7.4)


def test_net_charge_raises_on_empty_sequence() -> None:
    with pytest.raises(ValueError):
        net_charge_ph("")


def test_gravy_hydrophobicity_mean_of_kyte_doolittle_scores() -> None:
    # A=1.8, A=1.8, I=4.5, I=4.5 -> mean 3.15
    assert gravy_hydrophobicity("AAII") == pytest.approx(3.15)


def test_gravy_hydrophobicity_negative_for_polar_sequence() -> None:
    assert gravy_hydrophobicity("DDDD") < 0


def test_aggregation_propensity_all_windows_flagged_for_hydrophobic_run() -> None:
    result = aggregation_propensity("IIIII", window_size=5, threshold=1.0)
    assert result.fraction_high_hydrophobicity_windows == pytest.approx(1.0)
    assert result.num_windows == 1


def test_aggregation_propensity_no_windows_flagged_for_polar_run() -> None:
    result = aggregation_propensity("DDDDD", window_size=5, threshold=1.0)
    assert result.fraction_high_hydrophobicity_windows == pytest.approx(0.0)


def test_aggregation_propensity_raises_if_sequence_shorter_than_window() -> None:
    with pytest.raises(ValueError):
        aggregation_propensity("AA", window_size=5)
