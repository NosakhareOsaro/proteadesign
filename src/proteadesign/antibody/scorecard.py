"""Phase 3 orchestration: CDR-H3 generation -> scoring -> shared CandidateRow schema.

Reuses proteadesign.generative.esm_scoring and
proteadesign.generative.developability directly (not reimplemented) so
Phase 2 and Phase 3 developability/plausibility numbers are computed by
the exact same code — the schema-consistency hard requirement from
ADR-0003 applies to the *method*, not just the column names.

Filtering criterion (documented, applied to real generated candidates,
unlike Phase 2 where nothing was generated to filter): zero predicted
strong MHC-II binders (IEDB percentile rank < 2%, the standard
IEDB/NetMHCIIpan convention) among 15-mer windows that overlap the CDR-H3
span specifically — see proteadesign.antibody.immunogenicity.

**Two methodology corrections made after actually running this against
real data, documented here rather than silently fixed**:
1. IEDB requires >=15-residue windows, longer than an isolated CDR-H3
   (11 aa), so immunogenicity is screened against the full heavy chain.
   But an early version counted ALL strong-binder windows across the
   whole 121-residue chain — since every candidate shares the same
   framework and only ~11 residues differ, this count came out identical
   (4) for every candidate regardless of its actual CDR3 sequence: it was
   almost entirely measuring framework-derived immunogenicity, which no
   amount of CDR3 redesign can change. Fixed by restricting the count to
   windows that overlap the CDR3 span, which is what actually varies
   between candidates.
2. An early version also gated on instability index <= 40 (Guruprasad et
   al. 1990 convention). Every single candidate failed this — including
   the real wild-type trastuzumab CDR-H3 itself. That is a strong signal
   the metric isn't calibrated for ~11-residue fragments scored in
   isolation (it was validated on whole small proteins, where a
   folded/disulfide-stabilised context is implicit); rather than treat
   "the real trastuzumab CDR3 fails our stability filter" as acceptable,
   instability index was demoted to a reported-only metric, not a
   pass/fail gate.
"""

from __future__ import annotations

from dataclasses import dataclass

from proteadesign.antibody.admet import PeptideDescriptors, compute_peptide_descriptors
from proteadesign.antibody.framework import CDRSpan
from proteadesign.antibody.immunogenicity import (
    MHCIIBindingRow,
    count_strong_binders,
    filter_rows_overlapping_span,
    predict_mhcii_binding,
)
from proteadesign.generative.developability import (
    aggregation_propensity,
    gravy_hydrophobicity,
    net_charge_ph,
)
from proteadesign.generative.esm_scoring import (
    DEFAULT_MODEL_NAME,
    ESM2ScoreResult,
    compute_pseudo_perplexity,
)
from proteadesign.reporting.schema import CandidateRow


@dataclass(frozen=True)
class Phase3ScoredCandidate:
    candidate_row: CandidateRow
    esm2: ESM2ScoreResult
    admet: PeptideDescriptors
    mhcii_rows_full_chain: list[MHCIIBindingRow]
    num_strong_binders_cdr3_region: int


def score_cdr3_sequence(
    design_id: str,
    cdr_h3_sequence: str,
    heavy_chain_context: str,
    cdr3_span_in_context: CDRSpan,
    source_method: str,
) -> Phase3ScoredCandidate:
    """Score a single CDR-H3 sequence and assemble a schema-consistent CandidateRow.

    `heavy_chain_context` (the full heavy chain the CDR-H3 sits in) and
    `cdr3_span_in_context` (that CDR-H3's 0-indexed span within it) are
    used only for immunogenicity screening — see module docstring for why
    the full chain is queried but only CDR3-overlapping windows count
    toward the candidate's immunogenicity risk. Every other metric (ESM-2,
    developability, ADMET) is computed on `cdr_h3_sequence` alone, matching
    the "sequence" field in the resulting CandidateRow.

    Makes real network calls (IEDB) and loads real local models (ESM-2,
    peptides) — not exercised in CI. See tests/antibody/test_scorecard.py
    for what IS covered there (the pure status-decision logic).
    """
    esm2 = compute_pseudo_perplexity(cdr_h3_sequence, model_name=DEFAULT_MODEL_NAME)
    admet = compute_peptide_descriptors(cdr_h3_sequence)
    mhcii_rows = predict_mhcii_binding(heavy_chain_context)
    cdr3_rows = filter_rows_overlapping_span(
        mhcii_rows, cdr3_span_in_context.start + 1, cdr3_span_in_context.end
    )
    num_strong_cdr3_region = count_strong_binders(cdr3_rows)

    status = decide_status(num_strong_binders_cdr3_region=num_strong_cdr3_region)

    row = CandidateRow(
        design_id=design_id,
        paradigm="antibody_cdr",
        sequence=cdr_h3_sequence,
        hotspot_region="EC1_29_78",
        source_method=source_method,
        esm2_pseudo_perplexity=esm2.pseudo_perplexity,
        esm2_model=esm2.model_name,
        net_charge_ph7=net_charge_ph(cdr_h3_sequence, ph=7.4),
        gravy_hydrophobicity=gravy_hydrophobicity(cdr_h3_sequence),
        aggregation_propensity=aggregation_propensity(
            cdr_h3_sequence
        ).fraction_high_hydrophobicity_windows,
        colabfold_plddt=None,
        colabfold_iptm=None,
        status=status,
        notes=_build_notes(
            admet, num_strong_cdr3_region, count_strong_binders(mhcii_rows), mhcii_rows
        ),
    )
    return Phase3ScoredCandidate(
        candidate_row=row,
        esm2=esm2,
        admet=admet,
        mhcii_rows_full_chain=mhcii_rows,
        num_strong_binders_cdr3_region=num_strong_cdr3_region,
    )


def decide_status(num_strong_binders_cdr3_region: int) -> str:
    """Pure pass/fail decision — fully covered in CI without any network/model call.

    See module docstring for why this gates on CDR3-region immunogenicity
    only, and why instability index is reported (in notes) but not gated on.
    """
    if num_strong_binders_cdr3_region == 0:
        return "passed_filter"
    return "filtered_out"


def _build_notes(
    admet: PeptideDescriptors,
    num_strong_cdr3_region: int,
    num_strong_full_chain: int,
    mhcii_rows: list[MHCIIBindingRow],
) -> str:
    alleles = sorted({row.allele for row in mhcii_rows})
    return (
        f"Boman index {admet.boman_index:.2f}; instability index {admet.instability_index:.1f} "
        f"(reported only, not filter-gated — see scorecard.py docstring); "
        f"aliphatic index {admet.aliphatic_index:.1f}; hydrophobic moment {admet.hydrophobic_moment:.3f}. "
        f"MHC-II (IEDB netmhciipan_el, alleles {', '.join(alleles)}): "
        f"{num_strong_cdr3_region} strong binder window(s) overlapping CDR3 (rank<2%, "
        f"filter-gating), {num_strong_full_chain} across the full heavy chain (framework included)."
    )
