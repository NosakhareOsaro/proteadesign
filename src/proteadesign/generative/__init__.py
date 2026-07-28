"""Phase 2: de novo binder design (RFdiffusion + ProteinMPNN + ESM-2 scoring).

RFdiffusion/ProteinMPNN/ColabFold are documented CLI contracts, not
executed in this environment (no GPU — see docs/adr/0002-tooling-stack.md
and each module's docstring). ESM-2 scoring (esm_scoring.py) and the
developability heuristics (developability.py) are real, CPU-executed code.
See docs/methodology.md, Phase 2, for what was actually run.
"""
