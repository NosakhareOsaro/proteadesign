"""Unit tests for the pure parsing logic of proteadesign.antibody.immunogenicity.

Uses a real captured IEDB API response (see docstring) — does NOT make a
network call in CI. The live-network path is exercised manually/locally;
see docs/methodology.md, Phase 3.
"""

from __future__ import annotations

import pytest

from proteadesign.antibody.immunogenicity import (
    count_strong_binders,
    filter_rows_overlapping_span,
    parse_iedb_mhcii_response,
)

# Captured verbatim from a real IEDB tools_api/mhcii/ netmhciipan_el response
# (queried against the real CLDN18.2 EC1 sequence during Phase 3 development).
SAMPLE_IEDB_RESPONSE = """allele\tseq_num\tstart\tend\tlength\tcore_peptide\tpeptide\tscore\trank
HLA-DRB1*01:01\t1\t36\t50\t15\tYFTLLGLPA\tRGYFTLLGLPAMLQA\t0.6139\t2.4
HLA-DRB1*01:01\t1\t35\t49\t15\tYFTLLGLPA\tCRGYFTLLGLPAMLQ\t0.5874\t2.6
HLA-DRB1*01:01\t1\t1\t15\t15\tTQDLYNNPV\tQWSTQDLYNNPVTAV\t0.0064\t50.0
"""


def test_parse_iedb_mhcii_response_extracts_all_rows() -> None:
    rows = parse_iedb_mhcii_response(SAMPLE_IEDB_RESPONSE)
    assert len(rows) == 3
    assert rows[0].allele == "HLA-DRB1*01:01"
    assert rows[0].start == 36
    assert rows[0].end == 50
    assert rows[0].core_peptide == "YFTLLGLPA"
    assert rows[0].percentile_rank == pytest.approx(2.4)


def test_parse_iedb_mhcii_response_handles_empty_text() -> None:
    assert parse_iedb_mhcii_response("") == []


def test_parse_iedb_mhcii_response_raises_on_unexpected_header() -> None:
    with pytest.raises(ValueError):
        parse_iedb_mhcii_response("not\tthe\texpected\theader\nfoo\tbar\tbaz\tqux")


def test_count_strong_binders_uses_rank_threshold() -> None:
    rows = parse_iedb_mhcii_response(SAMPLE_IEDB_RESPONSE)
    # Two rows have rank < 2.0? Let's check: 2.4, 2.6, 50.0 -> none below 2.0
    assert count_strong_binders(rows, rank_threshold=2.0) == 0
    # With a looser threshold, the two ~2.4/2.6 rows count.
    assert count_strong_binders(rows, rank_threshold=3.0) == 2


def test_filter_rows_overlapping_span_keeps_only_overlapping_windows() -> None:
    rows = parse_iedb_mhcii_response(SAMPLE_IEDB_RESPONSE)
    # Rows span [36,50], [35,49], [1,15]. A span of [40,45] overlaps the
    # first two only.
    filtered = filter_rows_overlapping_span(rows, span_start_1indexed=40, span_end_1indexed=45)
    assert len(filtered) == 2
    assert all(row.start in (35, 36) for row in filtered)


def test_filter_rows_overlapping_span_excludes_non_overlapping() -> None:
    rows = parse_iedb_mhcii_response(SAMPLE_IEDB_RESPONSE)
    filtered = filter_rows_overlapping_span(rows, span_start_1indexed=16, span_end_1indexed=34)
    assert filtered == []
