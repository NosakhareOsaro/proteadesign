"""ColabFold re-prediction of target-binder complexes: CLI contract (not
executed here).

Per docs/adr/0002-tooling-stack.md, AlphaFold3 access is unavailable for
this project; ColabFold (AlphaFold2-Multimer via the hosted MMseqs2 MSA
server) is the documented substitute for re-predicting top candidate
complexes and obtaining pLDDT/ipTM. It still requires either a local GPU
(for the folding step, once MSAs are fetched from the hosted server) or a
Colab GPU runtime — neither is available in this environment, so it is not
run here. Every candidate row produced without a real ColabFold run has
`colabfold_plddt`/`colabfold_iptm` left as `None` with `status =
"generation_pending_gpu_run"` (see proteadesign.reporting.schema) — never a
fabricated placeholder number.

One-time setup (outside this repo):
    pip install "colabfold[alphafold]"

See docs/methodology.md, Phase 2, for the exact command this project would
use against Phase 2 candidate sequences.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def build_colabfold_command(
    input_fasta: Path,
    output_dir: Path,
    num_models: int = 1,
    num_recycles: int = 3,
) -> list[str]:
    """Construct the colabfold_batch command for target-binder complex
    re-prediction. `input_fasta` should contain one target:binder pair per
    entry, formatted per ColabFold's multimer convention (chains separated
    by ':').
    """
    return [
        "colabfold_batch",
        str(input_fasta),
        str(output_dir),
        "--num-models",
        str(num_models),
        "--num-recycle",
        str(num_recycles),
    ]


def run_colabfold(
    input_fasta: Path,
    output_dir: Path,
    num_models: int = 1,
    num_recycles: int = 3,
) -> subprocess.CompletedProcess[str]:
    """Run ColabFold. Requires colabfold + a GPU runtime — see module
    docstring. Not exercised in this environment or in CI.
    """
    cmd = build_colabfold_command(input_fasta, output_dir, num_models, num_recycles)
    return subprocess.run(cmd, capture_output=True, text=True, check=True)
