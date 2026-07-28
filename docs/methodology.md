# Methodology

This document is filled in progressively as each phase is implemented. It is
the working technical record that `reports/technical_report.md` (Phase 6)
draws its Methods and Results sections from; every number cited here must
correspond to a script and an output file in this repository.

## Novelty framing

Standard AI-driven protein design portfolio projects follow a fixed
pattern: pick a small soluble target (commonly PD-L1), run RFdiffusion,
run ProteinMPNN, re-predict with AlphaFold, filter on pLDDT, done. That
pattern demonstrates tool literacy but not methodological judgement.

This project differs in two concrete, verifiable ways:

1. **Target**: [Claudin-18.2 (CLDN18.2)](adr/0001-target-and-dual-paradigm-comparison.md)
   — a four-pass transmembrane tight-junction protein and the target of the
   FDA-approved therapeutic zolbetuximab — rather than a small soluble
   ectodomain. This is a harder structural problem (constrained short
   extracellular loops, isoform-specificity risk against the CLDN18.1
   paralog) and a genuinely clinically anchored one.
2. **Dual-paradigm head-to-head comparison with physics-based re-ranking**:
   de novo mini-protein binder design (Phase 2) and antibody-format CDR
   design (Phase 3) are run against the *same* epitope with a *shared*
   scoring schema, and the top candidates from both are re-ranked using
   short OpenMM MD relaxation + MM-GBSA binding free energy estimation
   (Phase 4), reporting the Spearman rank correlation between this
   physics-based ranking and the AI-confidence-only (pLDDT/ipTM) ranking.
   See [ADR-0003](adr/0003-physics-based-reranking.md).

## Target biology (CLDN18.2)

Claudin-18.2 is a splice variant of the CLDN18 gene, a member of the
claudin family of integral membrane tight-junction proteins with four
transmembrane helices and two extracellular loops (EC1, the larger loop
between TM1 and TM2, and EC2, the shorter loop between TM3 and TM4). In
healthy tissue it is normally confined to gastric mucosal tight junctions
and is not accessible to circulating antibodies; in gastric,
gastro-oesophageal junction, and a subset of pancreatic adenocarcinomas,
loss of epithelial polarity exposes CLDN18.2 on the cancer cell surface,
making it accessible as a therapeutic target. Zolbetuximab, an anti-CLDN18.2
monoclonal antibody, received FDA approval in 2024 for CLDN18.2-positive,
HER2-negative locally advanced unresectable or metastatic gastric/GEJ
adenocarcinoma, establishing CLDN18.2 as a clinically validated antigen.
CLDN18.2 and its close paralog CLDN18.1 (expressed in normal lung tissue)
differ primarily in a small number of residues concentrated in the EC1
loop; isoform selectivity is a real developability consideration for any
binder against this target, not an academic detail.

## Phase 1 — Structure & docking baseline

*To be completed in Phase 1.* Will document: exact structure source (PDB
ID or AlphaFold DB accession) and version used, epitope/hotspot
definition, docking protocol (AutoDock Vina), and baseline scores
(`results/phase1_structure_baseline.csv`).

## Phase 2 — De novo binder design

*To be completed in Phase 2.* Will document: RFdiffusion hotspot residue
selection and rationale, ProteinMPNN sequence design parameters, ESM-2
scoring/filtering thresholds and their justification, structure-prediction
tool actually used for re-prediction (see [ADR-0002](adr/0002-tooling-stack.md)
for the AlphaFold3 vs. ColabFold substitution decision), and developability
scorecard methodology.

## Phase 3 — Antibody-format design

*To be completed in Phase 3.* Will document: CDR3 generation approach
(AbLang/AntiBERTy), immunogenicity prediction tool actually used (and any
documented substitution if NetMHCIIpan access is unavailable), and how the
output schema is kept consistent with Phase 2's.

## Phase 4 — Physics-based re-ranking

*To be completed in Phase 4.* Will document: exact MD protocol (ensemble,
timestep, equilibration/production length, force field), MM-GBSA
implementation and solvation model, and the headline Spearman correlation
result comparing physics-based ranking to AI-confidence-only ranking.

## Limitations (running list, finalised in Phase 6)

- All results are computational; no wet-lab binding or expression data is
  generated or claimed anywhere in this project.
- Structure-prediction and generative tools are run at reduced scale
  and/or via CPU-feasible or hosted substitutes rather than full local
  GPU batch runs (see [ADR-0002](adr/0002-tooling-stack.md)); each
  substitution is disclosed next to the result it produced.
- MD relaxation and MM-GBSA are run at a short, portfolio/compute-budget
  appropriate scale, not production alchemical free-energy scale (see
  [ADR-0003](adr/0003-physics-based-reranking.md)).
