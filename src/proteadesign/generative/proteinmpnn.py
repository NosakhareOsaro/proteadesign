"""ProteinMPNN sequence design: CLI contract (not executed here).

Per docs/adr/0002-tooling-stack.md, ProteinMPNN is run in the same
hosted GPU session as RFdiffusion (Watson et al./Dauparas et al.
pipelines are normally chained together against freshly-generated
backbones), so it inherits the same execution gap in this environment —
there are no RFdiffusion backbones to design sequences for locally. Unlike
RFdiffusion, ProteinMPNN's own model (Dauparas et al., *Science* 2022) has
no custom CUDA kernels and can in principle run on CPU; it is kept
hosted-only here for pipeline consistency with the backbones it consumes,
not because it is itself GPU-bound.

One-time setup on a GPU/CPU machine (outside this repo):
    git clone https://github.com/dauparas/ProteinMPNN.git

See docs/methodology.md, Phase 2, for how this would be invoked against
real RFdiffusion backbone output.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def build_proteinmpnn_command(
    backbone_pdb_dir: Path,
    out_folder: Path,
    chains_to_design: str,
    num_seq_per_target: int = 8,
    sampling_temp: float = 0.1,
    seed: int = 42,
    proteinmpnn_script: Path = Path("protein_mpnn_run.py"),
) -> list[str]:
    """Construct the ProteinMPNN sequence-design command for a directory of
    backbone PDBs (as produced by RFdiffusion).
    """
    return [
        "python",
        str(proteinmpnn_script),
        "--pdb_path",
        str(backbone_pdb_dir),
        "--pdb_path_chains",
        chains_to_design,
        "--out_folder",
        str(out_folder),
        "--num_seq_per_target",
        str(num_seq_per_target),
        "--sampling_temp",
        str(sampling_temp),
        "--seed",
        str(seed),
    ]


def run_proteinmpnn(
    backbone_pdb_dir: Path,
    out_folder: Path,
    chains_to_design: str,
    num_seq_per_target: int = 8,
    sampling_temp: float = 0.1,
    seed: int = 42,
    proteinmpnn_script: Path = Path("protein_mpnn_run.py"),
) -> subprocess.CompletedProcess[str]:
    """Run ProteinMPNN. Requires the ProteinMPNN repo — see module
    docstring. Not exercised in this environment or in CI.
    """
    cmd = build_proteinmpnn_command(
        backbone_pdb_dir,
        out_folder,
        chains_to_design,
        num_seq_per_target,
        sampling_temp,
        seed,
        proteinmpnn_script,
    )
    return subprocess.run(cmd, capture_output=True, text=True, check=True)
