"""Cross-phase report and figure generation.

Consumes results/*.csv produced by the other modules; never fabricates or
synthesises figures from data not present in results/. schema.py defines
the candidate-table schema shared by Phase 2 (generative) and Phase 3
(antibody) — see ADR-0003.
"""
