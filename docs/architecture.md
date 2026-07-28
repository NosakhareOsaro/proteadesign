# Architecture

## Overview

ProteaDesign runs two independent binder-design paradigms against the same
CLDN18.2 epitope, scores both with a shared schema, and re-ranks the top
candidates from each using a physics-based free-energy estimate. See
[ADR-0001](adr/0001-target-and-dual-paradigm-comparison.md) for why this
target and comparison design were chosen, and
[ADR-0003](adr/0003-physics-based-reranking.md) for why the physics-based
re-ranking stage exists.

```mermaid
flowchart TD
    A[CLDN18.2 structure\nPhase 1: structure/] --> B[De novo binder design\nPhase 2: generative/]
    A --> C[Antibody-format design\nPhase 3: antibody/]
    B --> D[results/phase2_binder_candidates.csv]
    C --> E[results/phase3_antibody_candidates.csv]
    D --> F[Physics-based re-ranking\nPhase 4: md/]
    E --> F
    F --> G[results/phase4_reranking_comparison.csv]
    D --> H[Streamlit app\nPhase 5]
    E --> H
    G --> H
    G --> I[Technical report\nPhase 6: reports/]
```

## Package layout

```
src/proteadesign/
  structure/    Phase 1 — target structure prep, docking (smina, a Vina fork),
                PyMOL visualisation scripts
  generative/   Phase 2 — RFdiffusion + ProteinMPNN + ESM-2 scoring,
                developability heuristics, per-design reports
  antibody/     Phase 3 — AbLang2 CDR-H3 design, IEDB NetMHCIIpan-EL
                immunogenicity prediction, ADMET-adjacent descriptors,
                developability scorecard (schema-compatible with generative/)
  md/           Phase 4 — OpenMM relaxation, MM-GBSA estimation, rank
                correlation comparison against AI-confidence ranking
  reporting/    Cross-phase report and figure generation
```

Each module exposes a small, typed, testable Python API plus a CLI entry
point where relevant (e.g. `python -m proteadesign.structure.dock --help`).
Orchestration logic that depends on GPU-bound external tools (RFdiffusion,
ProteinMPNN, ColabFold — see [ADR-0002](adr/0002-tooling-stack.md)) is
written against a documented input/output contract so it is testable with
small mock/synthetic structures in CI, independent of whether the external
tool is actually invoked.

## Data flow contract

Phase 2 and Phase 3 both emit a candidate table with an identical column
schema (design ID, sequence, structure path, pLDDT/ipTM confidence,
developability metrics, immunogenicity metrics where applicable, paradigm
label). This is what makes the Phase 4 head-to-head re-ranking and the
Phase 5 comparison browser possible — schema consistency between the two
arms is treated as a hard requirement, not an implementation detail (see
[ADR-0003](adr/0003-physics-based-reranking.md)).

## Reproducibility

- All dependency versions are pinned in `pyproject.toml` / `environment.yml`.
- No raw structures, MSAs, or model weights are committed; `data/scripts/`
  contains documented, re-runnable download scripts (see `data/README.md`).
- Every number in `results/` or the technical report is produced by code in
  this repository; where a step is too compute-heavy to run at full scale
  in this environment, the reduced-scale version that was actually run is
  documented next to the result, with an explanation of how it would scale.
