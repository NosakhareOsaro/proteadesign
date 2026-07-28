"""RFdiffusion binder-scaffold generation: CLI contract (not executed here).

RFdiffusion (Watson et al., *Nature* 2023) requires an NVIDIA GPU — its
SE(3)-equivariant denoiser depends on custom CUDA kernels (the
`se3_transformer` package) with no CPU or Apple Silicon/MPS execution path.
This machine has no CUDA GPU, so RFdiffusion is not run in this
environment; per docs/adr/0002-tooling-stack.md this is a documented
hosted-execution (Colab / rented GPU) step, not a silently-skipped one.

`build_rfdiffusion_command` is a pure function — real, tested, and usable
today to construct the exact command a GPU machine would run. `run_rfdiffusion`
is the (unexecuted) subprocess wrapper for that GPU machine.

One-time setup on a GPU machine (outside this repo):
    git clone https://github.com/RosettaCommons/RFdiffusion.git
    cd RFdiffusion && pip install -e . && bash scripts/download_models.sh

See docs/methodology.md, Phase 2, for the exact command this project uses
against the EC1 hotspot (residues 29-78).
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def build_rfdiffusion_command(
    input_pdb: Path,
    output_prefix: Path,
    target_chain: str,
    hotspot_residues: list[int],
    binder_length_range: tuple[int, int] = (60, 100),
    num_designs: int = 100,
    rfdiffusion_script: Path = Path("scripts/run_inference.py"),
) -> list[str]:
    """Construct the RFdiffusion binder-design inference command.

    Follows the RFdiffusion binder-design contig syntax: the target chain's
    hotspot-containing region is held fixed (contigmap.contigs), a new
    binder chain of `binder_length_range` residues is diffused, and
    `ppi.hotspot_res` marks the residues RFdiffusion should bias contacts
    toward.
    """
    if not hotspot_residues:
        raise ValueError("hotspot_residues must be non-empty")

    hotspot_arg = "[" + ",".join(f"{target_chain}{r}" for r in hotspot_residues) + "]"
    min_len, max_len = binder_length_range
    contig = f"[{target_chain}1-{max(hotspot_residues)}/0 {min_len}-{max_len}]"

    return [
        "python",
        str(rfdiffusion_script),
        f"inference.input_pdb={input_pdb}",
        f"inference.output_prefix={output_prefix}",
        f"contigmap.contigs={contig}",
        f"ppi.hotspot_res={hotspot_arg}",
        f"inference.num_designs={num_designs}",
    ]


def run_rfdiffusion(
    input_pdb: Path,
    output_prefix: Path,
    target_chain: str,
    hotspot_residues: list[int],
    binder_length_range: tuple[int, int] = (60, 100),
    num_designs: int = 100,
    rfdiffusion_script: Path = Path("scripts/run_inference.py"),
) -> subprocess.CompletedProcess[str]:
    """Run RFdiffusion. Requires a GPU machine with RFdiffusion installed —
    see module docstring. Not exercised in this environment or in CI.
    """
    cmd = build_rfdiffusion_command(
        input_pdb,
        output_prefix,
        target_chain,
        hotspot_residues,
        binder_length_range,
        num_designs,
        rfdiffusion_script,
    )
    return subprocess.run(cmd, capture_output=True, text=True, check=True)
