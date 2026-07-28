# ADR-0002: Tooling Stack Choices

## Status

Accepted — 2026-07-28

## Context

The project has no local GPU. Structure prediction and generative design
tools (RFdiffusion, ProteinMPNN, AlphaFold2/3, ESM-2) are either
GPU-bound or offered as hosted services. The tooling decision therefore has
to be made per-module, weighing local CPU feasibility, hosted API/Colab
availability, and what is honestly reproducible by someone else reading
this repository without institutional compute access.

## Decision

| Module | Tool | Execution mode | Rationale |
|---|---|---|---|
| Structure baseline (Phase 1) | Public PDB/AlphaFold DB entry for CLDN18.2 | Local (download + parse only) | No prediction needed if adequate public structural coverage exists; documented exact source/version in `docs/methodology.md`. |
| Docking | smina (AutoDock Vina fork) + OpenBabel (receptor prep) + meeko (RDKit-based ligand PDBQT prep) | Local (CPU) | AutoDock Vina itself (`autodock-vina` conda package and the PyPI `vina` bindings) has no macOS ARM64 build and requires a manual Boost compile; smina (Koes, Baumgartner & Camacho, *J. Chem. Inf. Model.* 2013) is a peer-reviewed, actively used Vina fork that is CLI- and log-format-compatible and has a working conda-forge build for this platform. Substitution recorded here rather than silently made; see `environment.yml` for the same note. |
| Visualisation | PyMOL (open-source build) | Local | Scriptable `.pml` generation, no GPU requirement, standard in the field. |
| Scaffold generation (Phase 2) | RFdiffusion | Hosted (Colab / rented GPU instance) | GPU-bound diffusion model; no practical CPU path. Orchestration code is written against a documented API contract (input epitope/hotspots, output backbone PDBs) so it can be pointed at any RFdiffusion-serving backend. |
| Sequence design (Phase 2) | ProteinMPNN | Hosted (Colab / rented GPU instance) | Same GPU constraint as RFdiffusion; commonly co-located in the same pipeline run. |
| Confidence scoring / embeddings (Phase 2) | ESM-2, checkpoint `esm2_t6_8M_UR50D` (8M params), actually run locally | Local (CPU) | Genuinely executed, not just documented — this is the one Phase 2 generative component light enough to run without a GPU. `fair-esm` needs `torch`, installed via conda-forge (not pip) to avoid an OpenMP runtime conflict (`OMP: Error #15`) between conda's llvm-openmp and the pip PyTorch wheel's bundled libomp on macOS ARM64. |
| Complex re-prediction (Phase 2) | ColabFold (AlphaFold2-Multimer via MMseqs2 server) | Hosted (Colab / ColabFold hosted MSA server) | AlphaFold3 access is not available in this project; ColabFold is the documented, honest substitute. Every use of this substitution is labelled as such in results and the technical report — never silently presented as AF3 output. |
| Antibody CDR design (Phase 3) | AbLang2 (`ablang2-paired`), actually run locally | Local (CPU) | Genuinely executed: masked-infilling of CDR-H3 on a real public antibody framework (PDB 1N8Z). Needs `torch` — same conda-forge-not-pip note as ESM-2 applies (OMP Error #15). |
| Immunogenicity screening (Phase 3) | NetMHCIIpan-EL, actually run via the free public IEDB Analysis Resource API | Hosted (network call, no license/API key needed) | Standalone NetMHCIIpan needs a DTU Health Tech academic license, unavailable here — but IEDB hosts the same method as a free public REST endpoint (`tools_api/mhcii/`), which this project calls directly and genuinely. Not a heuristic substitute; not exercised in CI since it depends on an external service being reachable. |
| ADMET-adjacent descriptors (Phase 3) | `peptides` package (Boman index, instability index, aliphatic index, hydrophobic moment), actually run locally | Local (CPU) | Full small-molecule ADMET tools (SwissADME, pkCSM) are web-form-only and target Lipinski-rule molecules, not peptides — these descriptors are the honest, real, literature-established alternative for a CDR loop, not a claim of full ADMET prediction. |
| MD relaxation + binding free energy (Phase 4) | OpenMM + MM-GBSA (via `openmm` + `mdtraj`/`pdbfixer` and a GBSA implicit-solvent estimator) | Local (CPU; short protocol by design) | OpenMM runs acceptably on CPU for the short, reduced-scale protocol used here (see ADR-0003); avoids a GPU dependency for the project's core novel contribution so it remains independently reproducible. |
| App/demo (Phase 5) | Streamlit | Local / HuggingFace Spaces | Lightweight, free-tier-deployable, standard for ML portfolio demos. |

General principle: **every module that has a hard GPU dependency is
orchestration code against a documented external API/hosted-run contract,
never a fabricated or mocked "prediction."** Where a smaller, CPU-feasible
substitute is used instead of the largest available model (e.g. ESM-2 8M
instead of 15B, ColabFold instead of AlphaFold3), this is stated explicitly
next to the result it produced, along with what using the full-scale tool
would be expected to change.

## Consequences

- The pipeline is runnable end-to-end by a reader without a local GPU,
  which matters for reproducibility claims (Global Rule 5) and for a
  reviewer actually being able to verify the work.
- Some modules (RFdiffusion, ProteinMPNN, ColabFold) require a manual
  hosted-run step rather than a single local batch command; this is
  documented per-module rather than hidden behind a false "just run this
  script" claim.
- Model-scale substitutions (ESM-2 small checkpoint, ColabFold vs AF3) are
  a deliberate compute-budget decision, disclosed everywhere they affect a
  reported number.
