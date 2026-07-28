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
pancreatic adenocarcinomas. It is the target of zolbetuximab-clzb (Vyloy™),
which the FDA approved on October 18, 2024, in combination with
fluoropyrimidine- and platinum-containing chemotherapy, for first-line
treatment of adults with locally advanced unresectable or metastatic
HER2-negative, CLDN18.2-positive gastric or GEJ adenocarcinoma — see
[References](#references) [1]–[3]. This approval is the clinical validation
anchor for the target choice in this ADR.

Unlike PD-L1's single Ig-like extracellular domain, CLDN18.2 presents two
short extracellular loops (EC1 and EC2) constrained by four transmembrane
helices, and isoform specificity against the very close paralog CLDN18.1 is
a genuine, clinically-relevant design constraint — off-target binding to
CLDN18.1 (expressed in normal lung tissue) is a real developability risk,
not a toy problem.

> **VERIFIED** (2026-07-28, author sign-off — supersedes the prior
> NEEDS-VERIFICATION flag on this claim; same resolution recorded in
> `docs/methodology.md`): checked against CLDN18.2 antibody patent
> literature (Astellas/Ganymed) rather than UniProt alone, since these
> patents document the specific epitope boundaries and residue-level
> selectivity data that actual therapeutic antibody discovery programs
> worked against — see [References](#references) [4]–[5]:
> - EC1 (loop 1) spans approximately residues 27–81, most commonly cited
>   as residues **29–78**.
> - EC2 (loop 2) spans approximately residues **140–180**.
> - CLDN18.1/CLDN18.2 selectivity is a well-established, deliberately
>   engineered property of existing therapeutic antibodies (commonly a
>   20–100x affinity differential between isoforms), and most
>   characterized CLDN18.2-selective antibodies target **EC1
>   specifically**, with some explicitly excluding EC2 binding.
>
> These patent-cited ranges are close to but not identical to the
> UniProt-derived TOPO_DOM ranges used for the Phase 1 structural/pLDDT
> analysis (EC1 28–80, EC2 144–174; see `docs/methodology.md`) — the
> patent ranges reflect the literature convention for the
> antibody-targeted epitope specifically, and are what Phase 2 hotspot
> selection uses.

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

- **Target**: CLDN18.2, extracellular epitope (EC1/EC2 loop region).
- **Hotspot region**: **EC1 (residues 29–78) is the PRIMARY hotspot
  region** for Phase 2 RFdiffusion scaffold generation and Phase 3
  antibody CDR design, for two independent, converging reasons:
  1. **Structural confidence**: in the Phase 1 AlphaFold DB model, EC1
     has mean pLDDT ~77 (band: Confident) vs. EC2's ~64 (band: Low) —
     see `docs/methodology.md` Phase 1. Designing against a
     lower-confidence backbone carries materially higher risk that the
     modelled geometry doesn't match reality.
  2. **Precedent**: per the patent literature verified above, existing
     CLDN18.2-selective therapeutic antibodies predominantly target EC1,
     with some explicitly excluding EC2 — i.e. EC1 is the epitope region
     with actual precedent for supporting a selective, developable
     binder.
  EC2 (residues 140–180) is retained as a **SECONDARY/exploratory**
  hotspot region only — its lower structural confidence is an explicit,
  disclosed limitation on any EC2-targeted design, not a silently
  accepted risk. An EC2-focused design run is documented as candidate
  future work (see `docs/methodology.md`, Phase 2) rather than in scope
  for the primary Phase 2 run.
- **Project structure**: run both design paradigms — (1) de novo
  mini-protein binder generation and (2) antibody-format CDR design —
  against the *same* EC1 epitope on the *same* target, using a *shared*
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
- Because Phase 2/3 designs are concentrated on EC1, the project's binder
  candidates will not be directly evaluated against the EC2 epitope; any
  future EC2-targeted work would need its own structural-confidence
  caveat carried through to that work's results, not just this ADR.

## References

1. U.S. Food and Drug Administration. *FDA approves zolbetuximab-clzb with
   chemotherapy for CLDN18.2-positive gastric or gastroesophageal junction
   adenocarcinoma.* Oncology (Cancer) Approvals & Safety Notifications,
   October 18, 2024.
2. Shitara, K. et al. *Zolbetuximab plus mFOLFOX6 in patients with
   CLDN18.2-positive, HER2-negative, untreated, locally advanced
   unresectable or metastatic gastric or gastro-oesophageal junction
   adenocarcinoma (SPOTLIGHT): a multicentre, randomised, double-blind,
   phase 3 trial.* Lancet. 2023. ClinicalTrials.gov identifier:
   NCT03504397.
3. Shah, M. A. et al. *Zolbetuximab plus CAPOX in CLDN18.2-positive,
   HER2-negative, untreated, locally advanced unresectable or metastatic
   gastric or gastro-oesophageal junction adenocarcinoma (GLOW): a
   randomised, double-blind, phase 3 trial.* Nature Medicine. 2023.
   ClinicalTrials.gov identifier: NCT03653507.
4. Ganymed Pharmaceuticals AG / Astellas Pharma Inc. *Claudin-18.2-specific
   immunoreceptors and T cell epitopes.* U.S. Patent US11713346.
5. Ganymed Pharmaceuticals AG. *Antibodies for treatment of cancer
   expressing claudin 18.2.* U.S. Patent US9433675.
