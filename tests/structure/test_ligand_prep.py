"""Unit tests for proteadesign.structure.ligand_prep (RDKit-only; no meeko required)."""

from __future__ import annotations

import pytest
from rdkit import Chem

from proteadesign.structure.ligand_prep import smiles_to_3d_mol


def test_smiles_to_3d_mol_embeds_conformer() -> None:
    ligand = smiles_to_3d_mol("benzene", "c1ccccc1", seed=42)
    assert ligand.name == "benzene"
    assert ligand.mol.GetNumConformers() == 1
    assert (
        ligand.mol.GetNumAtoms() > Chem.MolFromSmiles("c1ccccc1").GetNumAtoms()
    )  # explicit Hs added


def test_smiles_to_3d_mol_is_deterministic_with_fixed_seed() -> None:
    a = smiles_to_3d_mol("benzene", "c1ccccc1", seed=42)
    b = smiles_to_3d_mol("benzene", "c1ccccc1", seed=42)
    conf_a = a.mol.GetConformer().GetPositions()
    conf_b = b.mol.GetConformer().GetPositions()
    assert (conf_a == conf_b).all()


def test_smiles_to_3d_mol_raises_on_invalid_smiles() -> None:
    with pytest.raises(ValueError):
        smiles_to_3d_mol("bogus", "not_a_smiles(((")
