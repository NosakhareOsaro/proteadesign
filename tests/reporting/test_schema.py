"""Unit tests for proteadesign.reporting.schema."""

from __future__ import annotations

from pathlib import Path

import pytest

from proteadesign.reporting.schema import (
    CANDIDATE_CSV_FIELDNAMES,
    CandidateRow,
    write_candidates_csv,
)


def _make_row(**overrides: object) -> CandidateRow:
    defaults: dict[str, object] = dict(
        design_id="test-001",
        paradigm="de_novo_scaffold",
        sequence="ACDEFG",
        hotspot_region="EC1_29_78",
        source_method="wild_type_reference",
        esm2_pseudo_perplexity=1.5,
        esm2_model="esm2_t6_8M_UR50D",
        net_charge_ph7=-0.5,
        gravy_hydrophobicity=0.1,
        aggregation_propensity=0.2,
        colabfold_plddt=None,
        colabfold_iptm=None,
        status="reference_baseline",
        notes="",
    )
    defaults.update(overrides)
    return CandidateRow(**defaults)  # type: ignore[arg-type]


def test_candidate_row_rejects_invalid_paradigm() -> None:
    with pytest.raises(ValueError):
        _make_row(paradigm="not_a_real_paradigm")


def test_candidate_row_rejects_invalid_status() -> None:
    with pytest.raises(ValueError):
        _make_row(status="not_a_real_status")


def test_write_candidates_csv_writes_header_and_rows(tmp_path: Path) -> None:
    rows = [_make_row(design_id="a"), _make_row(design_id="b")]
    out_csv = tmp_path / "candidates.csv"
    write_candidates_csv(rows, out_csv)

    content = out_csv.read_text().splitlines()
    assert content[0] == ",".join(CANDIDATE_CSV_FIELDNAMES)
    assert "a" in content[1]
    assert "b" in content[2]
