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
   FDA-approved therapeutic zolbetuximab-clzb (Vyloy™) [1]–[3] — rather
   than a small soluble ectodomain. This is a harder structural problem
   (constrained short extracellular loops, isoform-specificity risk
   against the CLDN18.1 paralog — **NEEDS-VERIFICATION**, see below) and a
   genuinely clinically anchored one.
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
transmembrane helices. In healthy tissue it is normally confined to
gastric mucosal tight junctions and is not accessible to circulating
antibodies; in gastric, gastro-oesophageal junction, and a subset of
pancreatic adenocarcinomas, loss of epithelial polarity exposes CLDN18.2
on the cancer cell surface, making it accessible as a therapeutic target.

The FDA approved zolbetuximab-clzb (Vyloy™) on October 18, 2024, in
combination with fluoropyrimidine- and platinum-containing chemotherapy,
for first-line treatment of adults with locally advanced unresectable or
metastatic HER2-negative, CLDN18.2-positive gastric or GEJ adenocarcinoma
[1], supported by the phase 3 SPOTLIGHT (NCT03504397) [2] and GLOW
(NCT03653507) [3] trials. This establishes CLDN18.2 as a clinically
validated antigen and is the sourced claim this project's target choice
is anchored to.

> **NEEDS-VERIFICATION** (author sign-off required before Phase 2 hotspot
> selection depends on it): the claudin four-pass topology is well
> established for the claudin family generally, but the specific
> extracellular-loop assignment used for hotspot planning (EC1 = larger
> loop between TM1/TM2, EC2 = shorter loop between TM3/TM4) and the claim
> that CLDN18.2 and its close paralog CLDN18.1 differ primarily in a small
> number of EC1 residues have not yet been checked against UniProt/PubMed
> primary sources for CLDN18.2 specifically. **TODO(author): verify the
> EC1/EC2 residue-range assignment and the CLDN18.1/CLDN18.2 divergence
> claim before Phase 2 selects RFdiffusion hotspot residues against them.**
> Same flag is recorded in
> [ADR-0001](adr/0001-target-and-dual-paradigm-comparison.md).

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
