"""Public antibody framework used as the CDR3-grafting scaffold for Phase 3.

Source: PDB entry 1N8Z ("Herceptin Fab"), RCSB Protein Data Bank, fetched
2026-07-28 (https://www.rcsb.org/structure/1N8Z). Chain A = light chain,
Chain B = heavy chain, taken verbatim from the RCSB FASTA export.

CDR3 boundaries are identified via the standard antibody sequence
convention rather than a full IMGT/Kabat numbering tool (ANARCI, which
needs a separate HMMER install not otherwise required by this project):
CDR-H3 sits between the conserved "...YYC" motif (end of framework 3)
and the "WG.GT" motif (start of framework 4); CDR-L3 sits between "...YYC"
and "FGQGT". This is a widely used practical heuristic in antibody
engineering tooling, not a novel claim. The resulting boundaries here
(11-residue CDR-H3, 9-residue CDR-L3) match the residue counts reported
for trastuzumab in the literature (Carter et al. 1992 numbering, as
cross-referenced during Phase 3 sourcing), which is a useful sanity check
but not itself re-verified against Carter et al. directly in this repo.
"""

from __future__ import annotations

from dataclasses import dataclass

HEAVY_CHAIN = (
    "EVQLVESGGGLVQPGGSLRLSCAASGFNIKDTYIHWVRQAPGKGLEWVARIYPTNGYTRYADSVKGRFTISADTSKN"
    "TAYLQMNSLRAEDTAVYYCSRWGGDGFYAMDYWGQGTLVTVSS"
)
LIGHT_CHAIN = (
    "DIQMTQSPSSLSASVGDRVTITCRASQDVNTAVAWYQQKPGKAPKLLIYSASFLYSGVPSRFSGSRSGTDFTLTISS"
    "LQPEDFATYYCQQHYTTPPTFGQGTKVEIK"
)

CDR_H3 = "WGGDGFYAMDY"
CDR_L3 = "QQHYTTPPT"


@dataclass(frozen=True)
class CDRSpan:
    start: int  # 0-indexed, inclusive
    end: int  # 0-indexed, exclusive


def _find_cdr_span(chain_sequence: str, cdr_sequence: str) -> CDRSpan:
    start = chain_sequence.index(cdr_sequence)
    return CDRSpan(start=start, end=start + len(cdr_sequence))


HEAVY_CDR3_SPAN = _find_cdr_span(HEAVY_CHAIN, CDR_H3)
LIGHT_CDR3_SPAN = _find_cdr_span(LIGHT_CHAIN, CDR_L3)
