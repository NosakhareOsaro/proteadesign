"""Receptor PDB -> PDBQT conversion for docking.

Uses OpenBabel (`obabel`) to add Gasteiger partial charges and polar
hydrogens and mark the receptor rigid. This is a lighter-weight
alternative to the full MGLTools/ADFR `prepare_receptor` workflow —
disclosed here as a portfolio/compute-budget simplification, not hidden;
see docs/methodology.md (Phase 1) and docs/adr/0002-tooling-stack.md.
"""

from __future__ import annotations

import subprocess
from pathlib import Path


def convert_receptor_to_pdbqt(
    receptor_pdb: Path,
    out_pdbqt: Path,
    obabel_binary: str = "obabel",
) -> Path:
    """Convert a receptor PDB file to a docking-ready rigid PDBQT file.

    Requires the `obabel` binary on PATH (installed via environment.yml).
    Not exercised in CI — this is a thin subprocess wrapper with no
    parsing logic of its own to unit test.
    """
    out_pdbqt.parent.mkdir(parents=True, exist_ok=True)
    cmd = [
        obabel_binary,
        str(receptor_pdb),
        "-O",
        str(out_pdbqt),
        "-xr",  # rigid receptor
        "-p",
        "7.4",  # protonate at physiological pH
    ]
    subprocess.run(cmd, capture_output=True, text=True, check=True)
    return out_pdbqt
