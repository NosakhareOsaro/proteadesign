"""Shared candidate-table schema for Phase 2 (de novo scaffolds) and Phase 3
(antibody CDRs).

Per ADR-0003, schema consistency between the two design paradigms is a hard
requirement — it is what makes the Phase 4 head-to-head physics-based
re-ranking and the Phase 5 comparison browser possible. Both
`proteadesign.generative` and `proteadesign.antibody` must produce rows
matching `CandidateRow` / `CANDIDATE_CSV_FIELDNAMES`.
"""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
from pathlib import Path

#: "reference_baseline": wild-type sequence scored for pipeline validation,
#:   not a design candidate.
#: "generation_pending_gpu_run": a design that *would* exist once
#:   RFdiffusion/ProteinMPNN (Phase 2) or CDR generation (Phase 3) is run on
#:   GPU-accessible infrastructure — not yet materialised in this environment.
#: "passed_filter" / "filtered_out": a real generated design that has been
#:   scored and either passed or failed the documented filtering threshold.
CandidateStatus = str  # Literal-like; kept as str for csv.DictWriter simplicity

VALID_STATUSES = frozenset(
    {"reference_baseline", "generation_pending_gpu_run", "passed_filter", "filtered_out"}
)

VALID_PARADIGMS = frozenset({"de_novo_scaffold", "antibody_cdr"})


@dataclass(frozen=True)
class CandidateRow:
    design_id: str
    paradigm: str  # one of VALID_PARADIGMS
    sequence: str
    hotspot_region: str
    source_method: str
    esm2_pseudo_perplexity: float | None
    esm2_model: str
    net_charge_ph7: float | None
    gravy_hydrophobicity: float | None
    aggregation_propensity: float | None
    colabfold_plddt: float | None
    colabfold_iptm: float | None
    status: str  # one of VALID_STATUSES
    notes: str

    def __post_init__(self) -> None:
        if self.paradigm not in VALID_PARADIGMS:
            raise ValueError(
                f"Invalid paradigm {self.paradigm!r}, must be one of {VALID_PARADIGMS}"
            )
        if self.status not in VALID_STATUSES:
            raise ValueError(f"Invalid status {self.status!r}, must be one of {VALID_STATUSES}")


CANDIDATE_CSV_FIELDNAMES: tuple[str, ...] = (
    "design_id",
    "paradigm",
    "sequence",
    "hotspot_region",
    "source_method",
    "esm2_pseudo_perplexity",
    "esm2_model",
    "net_charge_ph7",
    "gravy_hydrophobicity",
    "aggregation_propensity",
    "colabfold_plddt",
    "colabfold_iptm",
    "status",
    "notes",
)


def write_candidates_csv(rows: list[CandidateRow], out_csv: Path) -> Path:
    """Write candidate rows to CSV with the fixed, shared schema."""
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(CANDIDATE_CSV_FIELDNAMES))
        writer.writeheader()
        for row in rows:
            writer.writerow(asdict(row))
    return out_csv
