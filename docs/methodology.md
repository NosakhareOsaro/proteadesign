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
   against the CLDN18.1 paralog — see Verified epitope literature below)
   and a genuinely clinically anchored one.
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

The claudin four-pass topology is well established for the claudin family
generally; the UniProt-derived TOPO_DOM assignment used for the Phase 1
structural/pLDDT analysis (EC1 = larger loop between TM1/TM2, residues
28–80; EC2 = shorter loop between TM3/TM4, residues 144–174) is confirmed
directly from UniProt P56856's feature annotations (see Phase 1 below).

> **VERIFIED — epitope/hotspot literature** (2026-07-28, author sign-off;
> supersedes the prior NEEDS-VERIFICATION flag; same resolution recorded
> in [ADR-0001](adr/0001-target-and-dual-paradigm-comparison.md)): checked
> against CLDN18.2 antibody patent literature [4]–[5], which documents the
> epitope boundaries and isoform-selectivity data that real therapeutic
> antibody discovery programs actually worked against:
> - EC1 (loop 1): ~residues 27–81, most commonly cited as **residues
>   29–78**.
> - EC2 (loop 2): ~residues **140–180**.
> - CLDN18.1/CLDN18.2 selectivity is a well-established, deliberately
>   engineered property of existing therapeutic antibodies (commonly a
>   20–100x affinity differential), and most characterized
>   CLDN18.2-selective antibodies target **EC1 specifically**, with some
>   explicitly excluding EC2 binding.
>
> These patent-cited ranges are close to, but not identical to, the
> UniProt TOPO_DOM ranges above (which describe general claudin
> topology, not the antibody-targeted epitope specifically). **Phase 2/3
> hotspot selection uses the patent-cited EC1 range (29–78)**, not the
> broader UniProt EC1 range, since it reflects actual epitope-targeting
> precedent rather than generic loop topology.
>
> **Hotspot decision**: EC1 (residues 29–78) is the **PRIMARY** hotspot
> region for Phase 2/3, for two independent, converging reasons — (1) EC1
> has substantially higher AlphaFold pLDDT confidence in the Phase 1
> model (~77, "Confident") than EC2 (~64, "Low" — see Phase 1 below), and
> (2) it is the region existing CLDN18.2-selective therapeutic antibodies
> predominantly target, per the patent literature above. EC2 (residues
> 140–180) is retained as a **SECONDARY/exploratory** region only — its
> lower structural confidence is disclosed as a limitation on any
> EC2-targeted design (here and in the eventual technical report), and an
> EC2-focused run is documented as candidate future work rather than
> in-scope for the Phase 2 primary run (see Phase 2 below).

## Phase 1 — Structure & docking baseline

**Structure source.** No experimentally determined (crystal or cryo-EM)
structure of CLDN18.2 is publicly available as of this writing (checked via
RCSB PDB text search on 2026-07-28; no hits for claudin-18 specifically,
though structures exist for other claudin family members, e.g. claudin-4
cryo-EM complexes). The receptor used is the AlphaFold Protein Structure
Database model **AF-P56856-2-F1**, model version 6 (isoform 2 of UniProt
entry P56856, i.e. CLDN18.2 specifically), downloaded via
`data/scripts/download_target_structures.py` from
`https://alphafold.ebi.ac.uk/files/AF-P56856-2-F1-model_v6.pdb`
(CC-BY-4.0). Full 261-residue chain A.

**Structure confidence (pLDDT).** Computed with
`proteadesign.structure.target.mean_plddt_for_region` directly on the
downloaded model:

| Region | Residues | Mean pLDDT | AlphaFold confidence band |
|---|---|---|---|
| Overall | 1–261 | 73.1 | Confident |
| TM1 | 7–27 | 93.8 | Very high |
| TM2 | 81–101 | 92.4 | Very high |
| TM3 | 123–143 | 93.5 | Very high |
| TM4 | 175–195 | 93.8 | Very high |
| EC1 | 28–80 | 77.1 | Confident |
| EC2 | 144–174 | 64.2 | **Low** |

All four transmembrane helices are modelled at very high confidence, as
expected for strongly sequence-conserved membrane-spanning segments. EC2
(the shorter extracellular loop, between TM3/TM4) falls in AlphaFold's
"low confidence" band (pLDDT < 70) — meaning the local backbone geometry
of EC2 in this model is *not* reliable enough to be treated as ground
truth. **This is an accepted, disclosed limitation, not treated as a
non-issue**: this pLDDT gap is one of the two converging reasons EC1 was
selected as the Phase 2/3 primary hotspot region over EC2 (see Novelty
framing above and ADR-0001) — any future EC2-targeted design work should
carry this same structural-confidence caveat forward explicitly.

**Docking protocol.** Engine: `smina` (Vina-compatible fork; see
[ADR-0002](adr/0002-tooling-stack.md)) via
`proteadesign.structure.dock.run_smina`. Receptor prepared with OpenBabel
(`proteadesign.structure.receptor_prep.convert_receptor_to_pdbqt`; Gasteiger
charges, polar hydrogens, pH 7.4 — a lighter-weight alternative to the full
MGLTools/ADFR `prepare_receptor` workflow, disclosed as a
compute/tooling-budget simplification). Ligands prepared with RDKit
(ETKDGv3 embedding, seed 42, MMFF94 optimisation) and meeko
(`proteadesign.structure.ligand_prep`).

Five small, chemically simple probe fragments (benzene, phenol, imidazole,
acetic acid, methanol) were docked into two independently defined 20 Å
cubic search boxes, each centred on the Cα centroid of one extracellular
domain (EC1 centroid and EC2 centroid respectively, from
`proteadesign.structure.target.region_ca_centroid`), at exhaustiveness=8,
seed=42. **These probes are explicitly infrastructure-validation and
pocket-characterisation ligands, not candidate CLDN18.2 binders** — no
biological relevance is claimed for them. Their purpose in this phase is
to (a) prove the receptor-prep → ligand-prep → dock → parse → visualise
pipeline runs correctly end-to-end on the real target structure, and (b)
establish a baseline docking-score distribution for the two extracellular
regions before Phase 2/3 generate actual protein-based binder candidates
(which are not docked with this small-molecule pipeline — see Phase 4 for
how those are evaluated instead).

**Results.** All 90 poses (5 ligands × 2 regions × up to 9 modes each) are
in `results/phase1_structure_baseline.csv`. Best (most negative) affinity
per ligand/region:

| Ligand | EC1 best (kcal/mol) | EC2 best (kcal/mol) |
|---|---|---|
| benzene | −4.0 | −4.0 |
| phenol | −4.8 | −4.4 |
| imidazole | −3.0 | −3.1 |
| acetic acid | −3.2 | −2.9 |
| methanol | −2.0 | −2.0 |

These are small-fragment-scale affinities (as expected for molecules this
size) and are **not** interpreted as evidence of a druggable pocket or any
claim about binder feasibility — they are a mechanical baseline. The
visualisation script `proteadesign.structure.visualize.generate_pocket_pml`
produced `results/phase1_pocket_view.pml` /
`results/phase1_pocket_view.png` (EC1 in blue, EC2 in orange, TM helices
in grey, an example docked phenol pose in magenta), rendered with
`pymol -cq results/phase1_pocket_view.pml`.

**Reproducing this phase** (requires `make setup`; smina/obabel/pymol come
from `environment.yml`, not the pip extras):

```bash
python -m data.scripts.download_target_structures

python - <<'PY'
from pathlib import Path
from proteadesign.structure.dock import run_smina, write_docking_results_csv
from proteadesign.structure.ligand_prep import smiles_to_3d_mol, write_ligand_pdbqt
from proteadesign.structure.receptor_prep import convert_receptor_to_pdbqt
from proteadesign.structure.target import EXTRACELLULAR_DOMAINS, load_structure, region_ca_centroid

receptor_pdb = Path("data/raw/AF-P56856-2-F1-model_v6.pdb")
receptor_pdbqt = convert_receptor_to_pdbqt(receptor_pdb, Path("data/interim/AF-P56856-2-F1_receptor.pdbqt"))

structure = load_structure(receptor_pdb)
centers = {name: region_ca_centroid(structure, "A", start, end) for name, (start, end) in EXTRACELLULAR_DOMAINS.items()}

probes = {
    "benzene": "c1ccccc1", "phenol": "c1ccc(O)cc1", "imidazole": "c1c[nH]cn1",
    "acetic_acid": "CC(=O)O", "methanol": "CO",
}
rows = []
for region_name, center in centers.items():
    for lig_name, smiles in probes.items():
        ligand_pdbqt = write_ligand_pdbqt(
            smiles_to_3d_mol(lig_name, smiles, seed=42), Path(f"data/interim/ligands/{lig_name}.pdbqt")
        )
        out_poses = Path(f"results/phase1_poses/{region_name}_{lig_name}_poses.pdbqt")
        for pose in run_smina(receptor_pdbqt, ligand_pdbqt, center, seed=42, out_poses_pdbqt=out_poses):
            rows.append({
                "ligand_name": lig_name, "ligand_smiles": smiles,
                "receptor_source": "AF-P56856-2-F1-model_v6", "docking_region": region_name,
                "mode": pose.mode, "affinity_kcal_mol": pose.affinity_kcal_mol,
                "rmsd_lower_bound": pose.rmsd_lower_bound, "rmsd_upper_bound": pose.rmsd_upper_bound,
            })
write_docking_results_csv(rows, Path("results/phase1_structure_baseline.csv"))
PY

pymol -cq results/phase1_pocket_view.pml  # regenerates results/phase1_pocket_view.png
```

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
4. Ganymed Pharmaceuticals AG / Astellas Pharma Inc. *Claudin-18.2-specific
   immunoreceptors and T cell epitopes.* U.S. Patent US11713346.
5. Ganymed Pharmaceuticals AG. *Antibodies for treatment of cancer
   expressing claudin 18.2.* U.S. Patent US9433675.
