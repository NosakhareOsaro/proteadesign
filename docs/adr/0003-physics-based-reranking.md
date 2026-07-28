# ADR-0003: Physics-Based Re-Ranking as the Core Novel Contribution

## Status

Accepted — 2026-07-28

## Context

The standard portfolio-project pipeline stops at AI confidence metrics:
generate candidates, re-predict the complex, rank by pLDDT/ipTM, done. This
is a reasonable filter but is known in the field to be an imperfect proxy
for actual binding affinity — confidence metrics reflect how *confident*
the structure predictor is in a plausible-looking complex, not a physical
free-energy estimate of binding. Relying on it alone to prioritise
candidates for (hypothetical) downstream synthesis is a real methodological
weak point, and simply repeating it on a new target would not constitute a
genuine technical contribution.

## Decision

Add a fourth pipeline stage (Phase 4) that takes the top-N candidates from
*both* design paradigms (Phase 2 de novo binders, Phase 3 antibody-format
designs) and:

1. Runs a short, explicitly reduced-scale OpenMM MD relaxation
   (equilibration + short production run; exact ns/timestep values are
   fixed and justified in `src/proteadesign/md/` docstrings and
   `docs/methodology.md` as a compute-budget decision, not hidden).
2. Estimates binding free energy (ΔG) via MM-GBSA on the relaxed
   trajectory.
3. Re-ranks candidates by MM-GBSA ΔG and computes the Spearman rank
   correlation between this physics-based ranking and the original
   AI-confidence-only ranking (pLDDT/ipTM).

The Spearman correlation is the project's headline "so what" result: it
quantifies, on this specific target and these specific candidate sets,
how much a lightweight physics-based step would have changed which
candidates get prioritised if only AI confidence metrics were used. A low
correlation is itself a meaningful, reportable finding (it shows AI
confidence and physical binding-energy estimates disagree materially on
this target); a high correlation is also meaningful (it shows the cheaper
metric was a reasonable proxy here). Either outcome is reported honestly —
this ADR does not presuppose which direction the result goes.

## Consequences

- **Positive**: this is the part of the project that cannot be produced by
  running someone else's Colab notebook end-to-end; it requires
  understanding MD setup, implicit-solvent free-energy estimation, and
  correlation-based benchmarking methodology, and produces a genuinely
  interpretable, defensible result.
- **Negative / accepted trade-off**: short MD relaxation and MM-GBSA are
  known to be noisy, approximate free-energy estimates relative to
  alchemical methods (FEP/TI) or long production MD. This is stated as an
  explicit limitation in the technical report (Phase 6), not glossed over.
  The protocol is a portfolio/compute-budget-appropriate demonstration of
  the *methodology*, not a claim of publication-grade binding affinity
  prediction.
- Requires the Phase 2 and Phase 3 candidate schemas to be identical
  (see `results/phase2_binder_candidates.csv` and
  `results/phase3_antibody_candidates.csv`), which is treated as a hard
  requirement enforced by the reporting module.
