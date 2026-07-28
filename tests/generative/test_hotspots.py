"""Unit tests for proteadesign.generative.hotspots."""

from __future__ import annotations

import pytest

from proteadesign.generative.hotspots import (
    EC1_PRIMARY_HOTSPOT,
    EC2_SECONDARY_HOTSPOT,
    HOTSPOT_REGIONS,
    get_hotspot_sequence,
)


def test_ec1_is_primary_and_ec2_is_secondary() -> None:
    priorities = {region.name: region.priority for region in HOTSPOT_REGIONS}
    assert priorities["EC1"] == "primary"
    assert priorities["EC2"] == "secondary"


def test_hotspot_ranges_match_patent_literature() -> None:
    assert EC1_PRIMARY_HOTSPOT == (29, 78)
    assert EC2_SECONDARY_HOTSPOT == (140, 180)


def test_get_hotspot_sequence_extracts_correct_range() -> None:
    region = HOTSPOT_REGIONS[0]  # EC1, 29-78
    chain_sequence = {i: "A" for i in range(1, 200)}
    chain_sequence[29] = "M"
    chain_sequence[78] = "K"
    seq = get_hotspot_sequence(chain_sequence, region)
    assert len(seq) == 50
    assert seq[0] == "M"
    assert seq[-1] == "K"


def test_get_hotspot_sequence_raises_on_missing_residues() -> None:
    region = HOTSPOT_REGIONS[0]
    incomplete_sequence = {i: "A" for i in range(29, 60)}  # missing 60-78
    with pytest.raises(ValueError):
        get_hotspot_sequence(incomplete_sequence, region)
