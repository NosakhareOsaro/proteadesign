"""RDKit-based small-molecule preparation for docking.

Phase 1 uses a small set of chemically simple probe fragments (see
data/scripts/download_target_structures.py docstring and
docs/methodology.md, Phase 1) purely to validate the docking pipeline
end-to-end and characterize the extracellular-pocket score landscape. No
biological relevance to CLDN18.2 is claimed for these probes — actual
binder candidates come from Phase 2 (de novo scaffolds) and Phase 3
(antibody CDRs), which are not docked with this small-molecule pipeline.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem


@dataclass(frozen=True)
class PreparedLigand:
    name: str
    smiles: str
    mol: Chem.Mol


def smiles_to_3d_mol(name: str, smiles: str, seed: int = 42) -> PreparedLigand:
    """Parse a SMILES string, add explicit hydrogens, and embed a 3D conformer.

    Uses ETKDGv3 embedding (seeded for reproducibility) followed by MMFF94
    geometry optimization. Raises ValueError if the SMILES is invalid or
    embedding fails.
    """
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Could not parse SMILES for ligand {name!r}: {smiles!r}")

    mol = Chem.AddHs(mol)
    # rdkit's PyPI wheel ships incomplete type stubs for rdkit.Chem.AllChem;
    # these attributes exist at runtime, mypy just can't see them.
    params = AllChem.ETKDGv3()  # type: ignore[attr-defined]
    params.randomSeed = seed
    embed_result = AllChem.EmbedMolecule(mol, params)  # type: ignore[attr-defined]
    if embed_result != 0:
        raise ValueError(f"3D embedding failed for ligand {name!r} ({smiles!r})")

    AllChem.MMFFOptimizeMolecule(mol)  # type: ignore[attr-defined]
    return PreparedLigand(name=name, smiles=smiles, mol=mol)


def write_ligand_pdbqt(ligand: PreparedLigand, out_path: Path) -> Path:
    """Write a docking-ready PDBQT file for a prepared ligand using meeko.

    meeko (Forli Lab) computes AutoDock atom types, Gasteiger partial
    charges, and rotatable bond assignments from the RDKit molecule —
    the modern replacement for the legacy MGLTools ligand-prep scripts.
    Imported lazily so that modules importing this file (and CLI --help)
    do not require meeko to be installed.
    """
    from meeko import MoleculePreparation, PDBQTWriterLegacy

    preparator = MoleculePreparation()
    setups = preparator.prepare(ligand.mol)
    pdbqt_string, is_ok, error_msg = PDBQTWriterLegacy.write_string(setups[0])
    if not is_ok:
        raise RuntimeError(f"meeko failed to prepare ligand {ligand.name!r}: {error_msg}")

    out_path.write_text(pdbqt_string)
    return out_path
