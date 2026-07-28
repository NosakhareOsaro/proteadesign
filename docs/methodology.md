# Methodology

This document is filled in progressively as each phase is implemented. It is
the working technical record that `reports/technical_report.md` (Phase 6)
draws its Methods and Results sections from; every number cited here must
correspond to a script and an output file in this repository.

## Tracked gaps / blockers

- **[#1](https://github.com/NosakhareOsaro/proteadesign/issues/1) — Phase 2
  has zero generated binder candidates, blocking Phase 4.**
  `results/phase2_binder_candidates.csv` contains only wild-type reference
  rows; RFdiffusion/ProteinMPNN require a CUDA GPU unavailable in this
  environment (see Phase 2 below and ADR-0002). Phase 4's entire purpose is
  a head-to-head comparison between Phase 2 and Phase 3 candidates, so it
  cannot run until this is resolved. **Resolution path**: run the exact
  commands already documented in the Phase 2 section below
  ("What was and wasn't executed in this environment") on a CUDA GPU
  machine or Colab, then append real rows to
  `results/phase2_binder_candidates.csv`.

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

**Hotspot region.** EC1 (residues 29–78) is the PRIMARY hotspot region;
EC2 (residues 140–180) is SECONDARY/exploratory only. Full rationale and
literature citations (Astellas/Ganymed CLDN18.2 antibody patents
US11713346, US9433675) are in [ADR-0001](adr/0001-target-and-dual-paradigm-comparison.md)
and `proteadesign.generative.hotspots`. Summary: EC1 has higher Phase 1
structural confidence (pLDDT ~77 vs EC2's ~64) and is the region existing
CLDN18.2-selective antibodies predominantly target.

**What was and wasn't executed in this environment.** Per
[ADR-0002](adr/0002-tooling-stack.md), RFdiffusion, ProteinMPNN, and
ColabFold are hosted/GPU-only tools:

- **RFdiffusion** (Watson et al., *Nature* 2023) requires a CUDA GPU — its
  SE(3)-equivariant denoiser has no CPU or Apple Silicon path. **Not run
  in this environment.** `proteadesign.generative.rfdiffusion.build_rfdiffusion_command`
  is real, tested code that constructs the exact command; e.g. against
  the EC1 hotspot on the Phase 1 receptor:
  ```
  python scripts/run_inference.py \
    inference.input_pdb=data/raw/AF-P56856-2-F1-model_v6.pdb \
    inference.output_prefix=out/design \
    contigmap.contigs=[A1-78/0 60-100] \
    ppi.hotspot_res=[A29,A30,...,A78] \
    inference.num_designs=100
  ```
  To run for real: on a CUDA GPU machine, `git clone
  https://github.com/RosettaCommons/RFdiffusion.git && cd RFdiffusion &&
  pip install -e . && bash scripts/download_models.sh`, then run the
  command above.
- **ProteinMPNN** (Dauparas et al., *Science* 2022) is kept hosted-only
  for pipeline consistency with the RFdiffusion backbones it would
  consume (there are none to design sequences for locally). **Not run in
  this environment.** `proteadesign.generative.proteinmpnn.build_proteinmpnn_command`
  is the real, tested command-builder; setup: `git clone
  https://github.com/dauparas/ProteinMPNN.git`.
- **ColabFold** re-prediction of candidate complexes (pLDDT/ipTM). **Not
  run in this environment** (no GPU runtime). `proteadesign.generative.colabfold.build_colabfold_command`
  is the real, tested command-builder; setup: `pip install
  "colabfold[alphafold]"`.
- **ESM-2** (Lin et al., *Science* 2023), checkpoint `esm2_t6_8M_UR50D`
  (8M params) — **genuinely run locally on CPU** (see Results below).
  This is the one Phase 2 generative component light enough to execute
  without a GPU (see ADR-0002 for the conda-vs-pip PyTorch/OpenMP note).
- **Developability heuristics** (net charge, GRAVY hydrophobicity,
  aggregation-propensity heuristic) — pure sequence math, **genuinely
  computed**, no external tool dependency at all.

**Consequence for results/phase2_binder_candidates.csv.** Because
RFdiffusion/ProteinMPNN generation did not run, there are no generated
binder candidates to report — an empty or fabricated candidate table
would misrepresent that. Instead, the CSV contains two **wild-type
reference rows** (`status = reference_baseline`, `source_method =
wild_type_reference`): the real EC1 (29–78) and EC2 (140–180) sequences
from the Phase 1 AlphaFold model, scored through the full real
ESM-2 + developability pipeline. Their purpose is to prove the scoring
machinery is correct on real biological sequence data, and to give a
concrete baseline to compare future generated designs against — not to
represent generated candidates. `colabfold_plddt`/`colabfold_iptm` are
`None` for these rows (no complex re-prediction has run).

**Results (actually computed):**

| design_id | region | ESM-2 pseudo-perplexity | net charge (pH 7.4) | GRAVY | aggregation heuristic |
|---|---|---|---|---|---|
| wt-ref-EC1_29_78 | EC1 (29–78) | 20.62 | −0.21 | −0.178 | 0.217 (10/46 windows) |
| wt-ref-EC2_140_180 | EC2 (140–180) | 20.13 | +0.94 | 0.495 | 0.351 (13/37 windows) |

Full rows in `results/phase2_binder_candidates.csv`; per-design markdown
reports in `results/phase2_design_reports/`.

**ESM-2 pseudo-perplexity metric.** Masked-marginal pseudo-perplexity:
for each position, mask it, take the model's log-probability of the true
residue given all other positions, and exponentiate the negative mean
log-probability over the sequence. Lower = the language model finds the
sequence more "natural." See `proteadesign.generative.esm_scoring` for
the implementation and citation.

**Filtering threshold rationale (documented now, applied once real
designs exist).** Two filters are planned for Phase 2 candidates once
RFdiffusion/ProteinMPNN are actually run:
1. **ColabFold pLDDT > 80** on the re-predicted complex — the
   conventional "high confidence" AlphaFold threshold (pLDDT bands:
   >90 very high, 70–90 confident, 50–70 low, <50 very low; see Phase 1's
   table above for the same bands applied to the Phase 1 receptor model).
2. **ESM-2 pseudo-perplexity not substantially above the wild-type
   reference** computed here (~20.1–20.6) — a candidate the language
   model finds much less natural than the real CLDN18.2 hotspot sequence
   itself is a plausibility red flag. The exact cutoff is intentionally
   left to be calibrated empirically against the real generated-candidate
   distribution once it exists, rather than fixed to an arbitrary number
   now — this is disclosed as an open item, not a filled-in-and-forgotten
   threshold.

**Reproducing the CPU-feasible parts of this phase** (requires `make
setup` with the `generative` extra; `torch` comes from `environment.yml`,
not pip — see ADR-0002):

```bash
python - <<'PY'
from pathlib import Path
from proteadesign.structure.target import load_structure, extract_sequence
from proteadesign.generative.hotspots import HOTSPOT_REGIONS, get_hotspot_sequence
from proteadesign.generative.esm_scoring import compute_pseudo_perplexity
from proteadesign.generative.developability import net_charge_ph, gravy_hydrophobicity, aggregation_propensity
from proteadesign.reporting.schema import CandidateRow, write_candidates_csv
from proteadesign.reporting.design_report import write_design_reports

structure = load_structure(Path("data/raw/AF-P56856-2-F1-model_v6.pdb"))
chain_sequence = extract_sequence(structure, "A")

rows = []
for region in HOTSPOT_REGIONS:
    seq = get_hotspot_sequence(chain_sequence, region)
    esm = compute_pseudo_perplexity(seq)
    agg = aggregation_propensity(seq)
    rows.append(CandidateRow(
        design_id=f"wt-ref-{region.name}_{region.start}_{region.end}",
        paradigm="de_novo_scaffold", sequence=seq,
        hotspot_region=f"{region.name}_{region.start}_{region.end}",
        source_method="wild_type_reference",
        esm2_pseudo_perplexity=esm.pseudo_perplexity, esm2_model=esm.model_name,
        net_charge_ph7=net_charge_ph(seq, ph=7.4), gravy_hydrophobicity=gravy_hydrophobicity(seq),
        aggregation_propensity=agg.fraction_high_hydrophobicity_windows,
        colabfold_plddt=None, colabfold_iptm=None, status="reference_baseline",
        notes="Wild-type CLDN18.2 hotspot sequence, NOT a generated binder candidate.",
    ))

write_candidates_csv(rows, Path("results/phase2_binder_candidates.csv"))
write_design_reports(rows, Path("results/phase2_design_reports"))
PY
```

## Phase 3 — Antibody-format design

Unlike Phase 2, this phase is entirely CPU-feasible and was run for real
end-to-end: no GPU-only tools, no unexecuted CLI contracts.

**Framework scaffold.** CDR-H3 is grafted onto a real, public antibody
framework: PDB entry 1N8Z ("Herceptin Fab", RCSB PDB), fetched 2026-07-28.
CDR-H3 (`WGGDGFYAMDY`, 11 aa) and CDR-L3 (`QQHYTTPPT`, 9 aa) boundaries
are identified via the standard "...YYC / WG.GT" and "...YYC / FGQGT"
anchor-motif convention rather than a full IMGT numbering tool (avoids an
ANARCI/HMMER dependency); the resulting lengths match literature-reported
values for trastuzumab. See `proteadesign.antibody.framework`.

**CDR-H3 generation.** AbLang2 (`ablang2-paired`, Olsen et al.), run
locally on CPU — genuinely executed, confirmed via direct API
inspection before use (not assumed from memory). AbLang2's `restore()`
fills masked ('*') positions with the single most likely residue
(argmax) given context — deterministic per input, not a sampler. To get
candidate diversity, each candidate masks a different random subset
(50–100%) of CDR-H3 positions (seeded via
`proteadesign.antibody.cdr_design.select_mask_positions`); different
surrounding context per masked position yields different infilled
residues. Verified empirically: 8 seeds produced 7 unique CDR-H3
sequences.

> **Disclosed methodological limitation**: this is NOT structure/epitope-
> conditioned design, unlike RFdiffusion (Phase 2), which explicitly
> diffuses against hotspot residues on the target structure. AbLang2
> infills using only antibody-sequence context; epitope relevance is
> assessed purely downstream (the same ESM-2/developability scoring as
> Phase 2), not baked into generation. Both design paradigms in this
> project therefore carry a real, disclosed limitation right now — Phase
> 2 generated nothing (GPU-blocked, see tracked gap #1), Phase 3
> generated CDR3s without epitope conditioning — and Phase 6 should
> discuss this honestly rather than imply either arm is complete.

**Immunogenicity screening.** NetMHCIIpan-EL, run for real via the free,
public IEDB Analysis Resource API
(`https://tools-cluster-interface.iedb.org/tools_api/mhcii/`) — connectivity
confirmed with a live curl request before writing any code against it.
This is the actual NetMHCIIpan method, not a heuristic substitute; the
DTU-licensed standalone tool was simply unnecessary once the free hosted
endpoint was confirmed reachable. Allele panel: `HLA-DRB1*01:01`,
`HLA-DRB1*07:01`, `HLA-DRB1*15:01` — a small illustrative reference set,
explicitly not full population coverage. See
`proteadesign.antibody.immunogenicity`.

**ADMET-adjacent descriptors.** The `peptides` package: Boman index
(Boman 2003), instability index (Guruprasad et al. 1990), aliphatic index
(Ikai 1980), hydrophobic moment (Eisenberg et al. 1984) — real,
literature-established descriptors, not a trained ADMET model and not
claimed as one (full small-molecule ADMET tools target Lipinski-rule
molecules, not peptides). See `proteadesign.antibody.admet`.

**Two methodology corrections made after actually running this against
real data** (documented rather than silently fixed — see
`proteadesign.antibody.scorecard` module docstring for the full
reasoning):
1. IEDB requires >=15-residue windows, longer than an isolated CDR-H3
   (11 aa), so immunogenicity is screened against the full 121-residue
   heavy chain. An early version counted ALL strong-binder windows across
   that whole chain — since every candidate shares the same framework,
   this came out identically 4 for every candidate regardless of its
   actual CDR3, i.e. it was measuring framework-derived immunogenicity
   that no CDR3 redesign could change. Fixed by restricting the count to
   windows overlapping the CDR3 span specifically.
2. An early version also gated pass/fail on instability index <= 40
   (Guruprasad convention). Every candidate failed — **including the
   real wild-type trastuzumab CDR-H3 itself**, scored in isolation. That
   is a clear signal the metric isn't calibrated for ~11-residue
   fragments scored out of their folded/disulfide-stabilised context
   (it was validated on whole small proteins). Rather than accept "the
   real trastuzumab CDR3 fails our own stability filter" as a shippable
   result, instability index was demoted to reported-only, not a gate.

**Filtering criterion (final).** Zero predicted strong MHC-II binders
(IEDB rank < 2%) among windows overlapping the CDR-H3 span. All 6 rows
(1 wild-type reference + 5 generated) pass under this criterion with the
3-allele panel used — meaning, honestly, that this particular filter did
not end up discriminating between these 5 candidates here; ESM-2
pseudo-perplexity (7.5–23.3 across the batch) and the developability
metrics are the more informative comparators for this batch, and a wider
allele panel is noted as a natural next step for a more discriminating
immunogenicity screen.

**Results.** `results/phase3_antibody_candidates.csv` (schema-identical
to `results/phase2_binder_candidates.csv`, `paradigm=antibody_cdr`);
per-design reports in `results/phase3_design_reports/`.

| design_id | sequence | ESM-2 pseudo-perplexity | net charge | GRAVY | status |
|---|---|---|---|---|---|
| wt-ref-CDR_H3 | WGGDGFYAMDY | 23.34 | −2.06 | −0.47 | passed_filter |
| cdr3-000 | DGGDGGGAFDY | 10.53 | −3.06 | −0.84 | passed_filter |
| cdr3-001 | DGGDGDYDFDY | 9.15 | −5.06 | −1.68 | passed_filter |
| cdr3-002 | WGGSGFYYFDY | 18.06 | −1.06 | −0.43 | passed_filter |
| cdr3-003 | DGYDGGGYMDY | 13.61 | −3.06 | −1.28 | passed_filter |
| cdr3-004 | DGGGGGGYFDY | 7.48 | −2.06 | −0.84 | passed_filter |

**Reproducing this phase:**

```bash
python -m proteadesign.antibody.cli generate --num-candidates 5 --seed 42
```

## Phase 4 — Physics-based re-ranking

**BLOCKED — see [tracked gap #1](https://github.com/NosakhareOsaro/proteadesign/issues/1)
above.** Phase 4's purpose is a head-to-head re-ranking comparison between
Phase 2 and Phase 3 candidates; Phase 2 currently has zero generated
candidates (GPU-only tools not run in this environment), so there is
nothing for Phase 4 to meaningfully compare yet. Not started until issue
#1 is resolved.

Once unblocked, this section will document: exact MD protocol (ensemble,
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
- Phase 4 is currently blocked on zero real Phase 2 candidates —
  [tracked gap #1](https://github.com/NosakhareOsaro/proteadesign/issues/1).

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
