# Design report: wt-ref-EC1_29_78

- **Paradigm**: de_novo_scaffold
- **Hotspot region**: EC1_29_78
- **Source method**: wild_type_reference
- **Status**: reference_baseline

## Sequence

```
QWSTQDLYNNPVTAVFNYQGLWRSCVRESSGFTECRGYFTLLGLPAMLQA
```

## Scores

| Metric | Value |
|---|---|
| ESM-2 pseudo-perplexity (esm2_t6_8M_UR50D) | 20.617 |
| Net charge (pH 7.4) | -0.211 |
| GRAVY hydrophobicity | -0.178 |
| Aggregation propensity (heuristic) | 0.217 |
| ColabFold pLDDT | not computed |
| ColabFold ipTM | not computed |

## Notes

Wild-type CLDN18.2 hotspot sequence, NOT a generated binder candidate. Demonstrates the ESM-2/developability scoring pipeline runs correctly end-to-end on real sequence data. RFdiffusion+ProteinMPNN generation requires GPU access unavailable in this environment; see docs/methodology.md Phase 2 for the exact commands to run it elsewhere.
