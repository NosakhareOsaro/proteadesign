"""Unit tests for proteadesign.reporting.design_report."""

from __future__ import annotations

from pathlib import Path

from proteadesign.reporting.design_report import generate_design_report, write_design_reports
from proteadesign.reporting.schema import CandidateRow


def _make_row() -> CandidateRow:
    return CandidateRow(
        design_id="test-001",
        paradigm="de_novo_scaffold",
        sequence="ACDEFG",
        hotspot_region="EC1_29_78",
        source_method="wild_type_reference",
        esm2_pseudo_perplexity=1.5,
        esm2_model="esm2_t6_8M_UR50D",
        net_charge_ph7=-0.5,
        gravy_hydrophobicity=0.1,
        aggregation_propensity=None,
        colabfold_plddt=None,
        colabfold_iptm=None,
        status="reference_baseline",
        notes="Example note.",
    )


def test_generate_design_report_includes_sequence_and_scores() -> None:
    report = generate_design_report(_make_row())
    assert "test-001" in report
    assert "ACDEFG" in report
    assert "1.500" in report
    assert "not computed" in report  # aggregation_propensity is None
    assert "Example note." in report


def test_write_design_reports_creates_one_file_per_candidate(tmp_path: Path) -> None:
    candidates = [_make_row()]
    paths = write_design_reports(candidates, tmp_path)
    assert len(paths) == 1
    assert paths[0].name == "test-001.md"
    assert paths[0].exists()
