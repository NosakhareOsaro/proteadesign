# ADR-0001: Target Selection (CLDN18.2) and Dual-Paradigm Comparison Design

## Status

Accepted — 2026-07-28

## Context

Portfolio and tutorial-derived protein design projects overwhelmingly target
PD-L1, IL-6, or other small, well-behaved, soluble extracellular domains
popularised by the RFdiffusion and AlphaFold tutorial ecosystem. This makes
it hard to distinguish genuine methodological engagement from a re-run
Colab notebook, both to a technical reviewer and to a visa caseworker
assessing "innovation" and "technical contribution."

We wanted a target that is:

1. **Clinically validated**, so the project is anchored to a real unmet
   medical need rather than an arbitrary academic benchmark.
2. **Structurally harder** than a single soluble domain, so the choice
   itself demonstrates judgement about tractability.
3. **Underused** in the public portfolio-project corpus, so the project
   reads as original work.

Claudin-18.2 (CLDN18.2) satisfies all three. It is a member of the claudin
family of four-pass transmembrane tight-junction proteins, normally
sequestered in gastric mucosal tight junctions but aberrantly exposed on the
cell surface in gastric, gastro-oesophageal junction (GEJ), and a subset of
pancreatic adenocarcinomas. It is the target of zolbetuximab, a monoclonal
antibody that received FDA approval in 2024 for CLDN18.2-positive,
HER2-negative locally advanced unresectable or metastatic gastric/GEJ
adenocarcinoma. Unlike PD-L1's single Ig-like extracellular domain,
CLDN18.2 presents two short extracellular loops (EC1 and EC2) constrained
by four transmembrane helices, and isoform specificity against the very
close paralog CLDN18.1 (which differs mainly in a handful of EC1 residues)
is a genuine, clinically-relevant design constraint — off-target binding to
CLDN18.1 (expressed in normal lung tissue) is a real developability risk,
not a toy problem.

A second, independent question was how to structure the project's
methodological contribution rather than just "run RFdiffusion on a new
target." Two design paradigms are used in practice to generate binders
against a validated antigen: (a) de novo mini-protein scaffold design
(RFdiffusion + ProteinMPNN + structure-prediction filtering), and (b)
antibody/CDR-format design (language-model-driven CDR generation on an
existing antibody scaffold). These paradigms are rarely benchmarked against
each other on the same epitope in public portfolio work, even though the
choice between them is a real, non-obvious decision biotech teams make
early in a discovery program (developability, manufacturability, and
immunogenicity profiles differ substantially between a mini-protein binder
and an antibody fragment).

## Decision

- **Target**: CLDN18.2, extracellular epitope (EC1/EC2 loop region;
  the exact hotspot residues are selected and justified in the
  RFdiffusion module documentation in Phase 2, since hotspot choice is
  itself a design decision made against a specific structure/model).
- **Project structure**: run both design paradigms — (1) de novo
  mini-protein binder generation and (2) antibody-format CDR design —
  against the *same* epitope on the *same* target, using a *shared*
  candidate-scoring schema (see ADR-0003 and `docs/methodology.md`) so
  results are directly comparable in a head-to-head report.

## Consequences

- **Positive**: the project demonstrates a real methodological
  comparison with a defensible "so what," is anchored to a clinically
  real target and an approved comparator therapeutic, and is materially
  differentiated from the standard PD-L1 tutorial pattern.
- **Negative / accepted trade-off**: a four-pass transmembrane target is
  harder to model and dock against than a small soluble ectodomain.
  Public structural coverage of the CLDN18.2 extracellular loops is more
  limited than for PD-L1; Phase 1 documents exactly which structure
  source (PDB entry or AlphaFold DB model) is used and its limitations.
- No wet-lab validation is performed or claimed anywhere in this project;
  all results are in-silico and are reported as such, with limitations
  stated explicitly in the technical report (Phase 6).
