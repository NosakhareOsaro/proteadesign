# Design report: wt-ref-CDR_H3

- **Paradigm**: antibody_cdr
- **Hotspot region**: EC1_29_78
- **Source method**: wild_type_reference
- **Status**: passed_filter

## Sequence

```
WGGDGFYAMDY
```

## Scores

| Metric | Value |
|---|---|
| ESM-2 pseudo-perplexity (esm2_t6_8M_UR50D) | 23.338 |
| Net charge (pH 7.4) | -2.063 |
| GRAVY hydrophobicity | -0.473 |
| Aggregation propensity (heuristic) | 0.000 |
| ColabFold pLDDT | not computed |
| ColabFold ipTM | not computed |

## Notes

Boman index 0.49; instability index 62.0 (reported only, not filter-gated — see scorecard.py docstring); aliphatic index 9.1; hydrophobic moment 0.204. MHC-II (IEDB netmhciipan_el, alleles HLA-DRB1*01:01, HLA-DRB1*07:01, HLA-DRB1*15:01): 0 strong binder window(s) overlapping CDR3 (rank<2%, filter-gating), 4 across the full heavy chain (framework included).
