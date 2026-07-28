"""Download the CLDN18.2 structure model used as the Phase 1 receptor.

Source: AlphaFold Protein Structure Database entry AF-P56856-2-F1,
UniProt accession P56856-2 (isoform 2 of human CLDN18, i.e. CLDN18.2),
AlphaFold Monomer v2.0 pipeline, model version 6 (retrieved 2026-07-28).
No experimentally determined (crystal/cryo-EM) structure of CLDN18.2 is
publicly available as of this writing (checked via RCSB PDB search);
the AlphaFold DB model is therefore the best available public structure
and is used with that caveat stated explicitly — see docs/methodology.md,
Phase 1, for the full disclosure including per-residue pLDDT summary.

AlphaFold DB structures are distributed under CC-BY-4.0.

Usage:
    python -m data.scripts.download_target_structures
"""

from __future__ import annotations

from pathlib import Path

import requests

ALPHAFOLD_ENTRY_ID = "AF-P56856-2-F1"
ALPHAFOLD_MODEL_VERSION = 6
ALPHAFOLD_PDB_URL = (
    f"https://alphafold.ebi.ac.uk/files/{ALPHAFOLD_ENTRY_ID}-model_v{ALPHAFOLD_MODEL_VERSION}.pdb"
)

RAW_DATA_DIR = Path(__file__).resolve().parents[1] / "raw"
OUT_PATH = RAW_DATA_DIR / f"{ALPHAFOLD_ENTRY_ID}-model_v{ALPHAFOLD_MODEL_VERSION}.pdb"


def download_cldn18_2_structure(out_path: Path = OUT_PATH, timeout_s: int = 30) -> Path:
    """Download the CLDN18.2 AlphaFold DB model to data/raw/ (gitignored)."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    response = requests.get(ALPHAFOLD_PDB_URL, timeout=timeout_s)
    response.raise_for_status()
    out_path.write_bytes(response.content)
    return out_path


if __name__ == "__main__":
    path = download_cldn18_2_structure()
    print(f"Downloaded {ALPHAFOLD_ENTRY_ID} (model v{ALPHAFOLD_MODEL_VERSION}) to {path}")
