"""Phase 3: antibody-format CDR design (AbLang2) and immunogenicity screening.

Unlike Phase 2, everything here is CPU-feasible and was actually run:
CDR-H3 diversification (cdr_design.py, AbLang2), immunogenicity screening
against the real IEDB NetMHCIIpan-EL API (immunogenicity.py), and
peptide-level ADMET-adjacent descriptors (admet.py). scorecard.py ties
these together into the shared CandidateRow schema (see
proteadesign.reporting.schema and ADR-0003) so Phase 4 can compare this
paradigm directly against Phase 2's once Phase 2 is unblocked (see
tracked gap: https://github.com/NosakhareOsaro/proteadesign/issues/1).
"""
