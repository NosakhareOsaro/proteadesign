# ProteaDesign

[![CI](https://github.com/NosakhareOsaro/proteadesign/actions/workflows/ci.yml/badge.svg)](https://github.com/NosakhareOsaro/proteadesign/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11-blue.svg)](pyproject.toml)

> **Status: Phase 3 (antibody-format design) complete.** Phase 2 has zero
> generated binder candidates (RFdiffusion/ProteinMPNN need a GPU this
> environment doesn't have — [tracked gap #1](https://github.com/NosakhareOsaro/proteadesign/issues/1)),
> which **blocks Phase 4** (MD re-ranking is a head-to-head comparison of
> Phase 2 vs. Phase 3 candidates and has nothing to compare yet). Phase 3
> itself is fully CPU-feasible and was run end-to-end for real.

## What this project is

ProteaDesign designs and computationally evaluates de novo mini-protein
binders and antibody-format binders against **Claudin-18.2 (CLDN18.2)**, a
validated tumour antigen in gastric/gastro-oesophageal-junction and a
subset of pancreatic adenocarcinomas (target of the FDA-approved
therapeutic zolbetuximab). It runs two binder-design paradigms —
de novo scaffold generation (RFdiffusion + ProteinMPNN + ESM-2) and
antibody CDR design (AbLang2) — head-to-head against the same
epitope with a shared scoring schema, then re-ranks the top candidates from
both using short OpenMM MD relaxation + MM-GBSA binding free energy
estimation, quantifying (via Spearman rank correlation) how much this
physics-based step changes prioritisation versus AI confidence metrics
(pLDDT/ipTM) alone.

See [`docs/methodology.md`](docs/methodology.md) for the full methodology
write-up and [`docs/adr/`](docs/adr/) for the design-decision record.

## Why this project is different

Most public AI-protein-design portfolio projects target PD-L1 or a similar
small soluble ectodomain and stop at "generate → predict → filter by
pLDDT." This project differs in two verifiable ways:

1. **Harder, clinically-anchored target**: CLDN18.2 is a four-pass
   transmembrane tight-junction protein with a real isoform-selectivity
   constraint (vs. paralog CLDN18.1), not a single soluble domain — see
   [ADR-0001](docs/adr/0001-target-and-dual-paradigm-comparison.md).
2. **A genuine methodological comparison, not a single pipeline run**: two
   design paradigms are benchmarked against each other on the same
   epitope, and a physics-based re-ranking stage is used to test whether
   AI-confidence-only prioritisation would have picked different
   candidates than a binding free energy estimate — see
   [ADR-0003](docs/adr/0003-physics-based-reranking.md).

## Architecture

See [`docs/architecture.md`](docs/architecture.md) for the full diagram and
module layout.

## Quickstart

```bash
git clone https://github.com/NosakhareOsaro/proteadesign.git
cd proteadesign
make setup            # conda env create + editable install
conda activate proteadesign
make test             # unit tests (no GPU/network required)
make lint typecheck    # ruff + black --check, mypy
```

Module-specific CLI usage, e.g.:

```bash
python -m proteadesign.structure.dock --help
python -m proteadesign.structure.dock run --help
```

is documented as each phase lands.

## Results

**Phase 1 — structure & docking baseline.** Receptor: AlphaFold DB model
AF-P56856-2-F1 (CLDN18.2, UniProt P56856-2) — no experimental CLDN18.2
structure is publicly available. Full pLDDT breakdown, docking protocol
(smina, EC1/EC2-centred search boxes, 5 pipeline-validation probe
fragments), and results table are in
[`docs/methodology.md`](docs/methodology.md#phase-1--structure--docking-baseline).
Data: [`results/phase1_structure_baseline.csv`](results/phase1_structure_baseline.csv).
Figure: [`results/phase1_pocket_view.png`](results/phase1_pocket_view.png)
(generated from [`results/phase1_pocket_view.pml`](results/phase1_pocket_view.pml)).

**Phase 2 — de novo binder design.** Hotspot: EC1 (residues 29–78),
primary, per patent-literature verification in
[ADR-0001](docs/adr/0001-target-and-dual-paradigm-comparison.md).
RFdiffusion/ProteinMPNN/ColabFold require a GPU this environment doesn't
have and were **not run** — real, tested CLI-contract code exists for all
three (`proteadesign.generative.{rfdiffusion,proteinmpnn,colabfold}`) with
exact commands to run them on a GPU machine, documented in
[`docs/methodology.md`](docs/methodology.md#phase-2--de-novo-binder-design).
ESM-2 scoring and the developability heuristics **were** genuinely run
locally on CPU, against the real wild-type EC1/EC2 sequences (as a
pipeline-validation baseline, not generated candidates — no fabricated
binder candidates are reported). Data:
[`results/phase2_binder_candidates.csv`](results/phase2_binder_candidates.csv).

**Phase 3 — antibody-format design.** Entirely CPU-feasible, run for real
end-to-end: CDR-H3 diversification via AbLang2 (masked infilling on a
real public framework, PDB 1N8Z), immunogenicity screening via the real
IEDB NetMHCIIpan-EL API, and ADMET-adjacent peptide descriptors (`peptides`
package). Two methodology bugs were found and fixed by actually running
this against real data — including discovering that the real wild-type
trastuzumab CDR-H3 fails a naively-applied stability filter, which led to
demoting that filter to reported-only rather than gating on it. Full
write-up: [`docs/methodology.md`](docs/methodology.md#phase-3--antibody-format-design).
Data: [`results/phase3_antibody_candidates.csv`](results/phase3_antibody_candidates.csv).

Phases 4–6 will add further rows here as they land, per the reproducibility
standard in [`CONTRIBUTING.md`](CONTRIBUTING.md). **Phase 4 is currently
blocked** — see the status note above and
[tracked gap #1](https://github.com/NosakhareOsaro/proteadesign/issues/1).

## Project status / roadmap

| Phase | Scope | Status |
|---|---|---|
| 0 | Repo scaffolding, ADRs, docs skeleton | ✅ Complete |
| 1 | Structure prep, docking baseline (smina) | ✅ Complete |
| 2 | RFdiffusion + ProteinMPNN + ESM-2 de novo binder design | ✅ Complete (GPU steps documented, not executed) |
| 3 | AbLang2 antibody-format design | ✅ Complete |
| 4 | OpenMM + MM-GBSA physics-based re-ranking | 🚫 Blocked — [issue #1](https://github.com/NosakhareOsaro/proteadesign/issues/1) |
| 5 | Streamlit app, packaging | ⬜ Not started |
| 6 | Technical report, visa evidence mapping, release | ⬜ Not started |

## License

[MIT](LICENSE). See [`CITATION.cff`](CITATION.cff) for citation metadata.
