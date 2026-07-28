"""Unit tests for proteadesign.structure.visualize — pure string templating, no PyMOL required."""

from __future__ import annotations

from pathlib import Path

from proteadesign.structure.visualize import generate_pocket_pml


def test_generate_pocket_pml_writes_expected_selections(tmp_path: Path) -> None:
    receptor = tmp_path / "receptor.pdb"
    receptor.write_text("mock")
    out_pml = tmp_path / "pocket.pml"

    result_path = generate_pocket_pml(
        receptor_path=receptor,
        chain_id="A",
        extracellular_domains={"EC1": (28, 80), "EC2": (144, 174)},
        out_pml_path=out_pml,
    )

    content = result_path.read_text()
    assert "load" in content
    assert "select EC1, chain A and resi 28-80" in content
    assert "select EC2, chain A and resi 144-174" in content
    assert "color marine, EC1" in content


def test_generate_pocket_pml_includes_ligand_poses_when_given(tmp_path: Path) -> None:
    receptor = tmp_path / "receptor.pdb"
    receptor.write_text("mock")
    poses = tmp_path / "poses.pdbqt"
    poses.write_text("mock")
    out_pml = tmp_path / "pocket.pml"

    generate_pocket_pml(
        receptor_path=receptor,
        chain_id="A",
        extracellular_domains={"EC1": (28, 80)},
        out_pml_path=out_pml,
        ligand_poses_path=poses,
    )

    content = out_pml.read_text()
    assert "load" in content
    assert "docked_poses" in content
