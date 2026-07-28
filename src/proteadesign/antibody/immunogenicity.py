"""T-cell (MHC-II) immunogenicity prediction via the IEDB Analysis Resource API.

Per docs/adr/0002-tooling-stack.md, standalone NetMHCIIpan requires a
DTU Health Tech academic license and manual download — unavailable in
this environment. The substitute used here is NOT a heuristic
approximation: it is the actual NetMHCIIpan-EL method, run for real via
IEDB's free, public, no-API-key REST endpoint
(https://tools-cluster-interface.iedb.org/tools_api/mhcii/), which is
NIH-funded infrastructure intended for exactly this kind of research use.
This is a genuine, executed network call, not a mocked or fabricated one
— but because it depends on an external service being reachable, it is
not exercised in CI (see tests/antibody/test_immunogenicity.py for what
IS covered there: the pure TSV-parsing logic).

Allele panel: a small, illustrative set of common HLA-DRB1 alleles
(DRB1*01:01, DRB1*07:01, DRB1*15:01) frequently used as a representative
reference panel in T-cell epitope screening tools. This is NOT full
population coverage — that would require IEDB's population coverage tool
and a much larger allele panel — and is disclosed as such.
"""

from __future__ import annotations

from dataclasses import dataclass

IEDB_MHCII_API_URL = "https://tools-cluster-interface.iedb.org/tools_api/mhcii/"

DEFAULT_ALLELE_PANEL: tuple[str, ...] = ("HLA-DRB1*01:01", "HLA-DRB1*07:01", "HLA-DRB1*15:01")
DEFAULT_METHOD = "netmhciipan_el"

# IEDB's %rank scale: <2% = strong binder (high immunogenicity risk),
# 2-10% = weak binder, >10% = non-binder. Standard IEDB/NetMHCIIpan
# convention, used directly (not re-derived) as the threshold below.
STRONG_BINDER_RANK_THRESHOLD = 2.0


@dataclass(frozen=True)
class MHCIIBindingRow:
    allele: str
    start: int
    end: int
    core_peptide: str
    peptide: str
    score: float
    percentile_rank: float


def parse_iedb_mhcii_response(response_text: str) -> list[MHCIIBindingRow]:
    """Parse the tab-separated response from the IEDB MHC-II binding API.

    Pure function — this is what is actually covered in CI (no network).
    """
    lines = [line for line in response_text.strip().splitlines() if line.strip()]
    if not lines:
        return []

    header = lines[0].split("\t")
    col_index = {name: i for i, name in enumerate(header)}
    required = {"allele", "start", "end", "core_peptide", "peptide", "score", "rank"}
    if not required.issubset(col_index):
        raise ValueError(f"Unexpected IEDB response header: {header}")

    rows = []
    for line in lines[1:]:
        fields = line.split("\t")
        rows.append(
            MHCIIBindingRow(
                allele=fields[col_index["allele"]],
                start=int(fields[col_index["start"]]),
                end=int(fields[col_index["end"]]),
                core_peptide=fields[col_index["core_peptide"]],
                peptide=fields[col_index["peptide"]],
                score=float(fields[col_index["score"]]),
                percentile_rank=float(fields[col_index["rank"]]),
            )
        )
    return rows


def count_strong_binders(
    rows: list[MHCIIBindingRow], rank_threshold: float = STRONG_BINDER_RANK_THRESHOLD
) -> int:
    """Number of predicted strong-binding 15-mer windows (immunogenicity risk flags)."""
    return sum(1 for row in rows if row.percentile_rank < rank_threshold)


def filter_rows_overlapping_span(
    rows: list[MHCIIBindingRow], span_start_1indexed: int, span_end_1indexed: int
) -> list[MHCIIBindingRow]:
    """Keep only rows whose [start, end] window overlaps a 1-indexed, inclusive span.

    Used to isolate CDR3-region immunogenicity risk from framework-derived
    risk: scoring the full heavy chain (required because IEDB needs >=15
    residues, longer than an isolated CDR-H3) means most windows are
    identical across every candidate sharing the same framework — only
    windows overlapping the CDR3 span actually differ between designs, so
    only those are meaningful for ranking CDR3 candidates against each
    other. See proteadesign.antibody.scorecard for how this is used.
    """
    return [
        row for row in rows if row.start <= span_end_1indexed and row.end >= span_start_1indexed
    ]


def predict_mhcii_binding(
    sequence: str,
    alleles: tuple[str, ...] = DEFAULT_ALLELE_PANEL,
    method: str = DEFAULT_METHOD,
    timeout_s: int = 60,
) -> list[MHCIIBindingRow]:
    """Query the real IEDB MHC-II binding prediction API for `sequence`.

    Genuinely makes a network request. Not exercised in CI.
    """
    import requests

    all_rows: list[MHCIIBindingRow] = []
    for allele in alleles:
        response = requests.post(
            IEDB_MHCII_API_URL,
            data={"method": method, "sequence_text": sequence, "allele": allele},
            timeout=timeout_s,
        )
        response.raise_for_status()
        all_rows.extend(parse_iedb_mhcii_response(response.text))
    return all_rows
