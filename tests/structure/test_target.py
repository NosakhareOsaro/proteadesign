"""Unit tests for proteadesign.structure.target using a small synthetic PDB.

No network or GPU required — this mock structure is a handful of residues,
not the real CLDN18.2 model (that is fetched separately by
data/scripts/download_target_structures.py, exercised manually/locally).
"""

from __future__ import annotations

from pathlib import Path

import pytest

from proteadesign.structure.target import (
    extract_plddt,
    extract_sequence,
    load_structure,
    mean_plddt_for_region,
    region_ca_centroid,
)


def _atom_line(
    serial: int,
    name: str,
    res_name: str,
    res_seq: int,
    x: float,
    y: float,
    z: float,
    b_factor: float,
) -> str:
    return (
        f"ATOM  {serial:5d}  {name:<3s}{res_name:>4s} A{res_seq:4d}    "
        f"{x:8.3f}{y:8.3f}{z:8.3f}  1.00{b_factor:6.2f}           {name[0]}"
    )


@pytest.fixture
def mock_pdb_path(tmp_path: Path) -> Path:
    lines = []
    serial = 1
    # Three residues with distinct pLDDT (B-factor) values and CA coordinates.
    residues = [
        (28, "ALA", 90.0, (0.0, 0.0, 0.0)),
        (29, "GLY", 80.0, (2.0, 0.0, 0.0)),
        (30, "SER", 70.0, (4.0, 0.0, 0.0)),
    ]
    for res_seq, res_name, plddt, (x, y, z) in residues:
        lines.append(_atom_line(serial, "N", res_name, res_seq, x, y, z, plddt))
        serial += 1
        lines.append(_atom_line(serial, "CA", res_name, res_seq, x + 0.5, y, z, plddt))
        serial += 1
    lines.append("TER")
    lines.append("END")

    path = tmp_path / "mock_target.pdb"
    path.write_text("\n".join(lines) + "\n")
    return path


def test_load_structure_parses_pdb(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    chain = structure[0]["A"]
    res_ids = [r.id[1] for r in chain]
    assert res_ids == [28, 29, 30]


def test_extract_plddt_reads_bfactor(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    plddts = extract_plddt(structure, chain_id="A")
    assert [p.res_seq for p in plddts] == [28, 29, 30]
    assert [p.plddt for p in plddts] == pytest.approx([90.0, 80.0, 70.0])


def test_mean_plddt_for_region(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    plddts = extract_plddt(structure, chain_id="A")
    assert mean_plddt_for_region(plddts, 28, 29) == pytest.approx(85.0)


def test_mean_plddt_for_region_raises_on_empty_range(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    plddts = extract_plddt(structure, chain_id="A")
    with pytest.raises(ValueError):
        mean_plddt_for_region(plddts, 500, 510)


def test_region_ca_centroid(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    centroid = region_ca_centroid(structure, chain_id="A", start=28, end=30)
    assert centroid == pytest.approx((2.5, 0.0, 0.0), abs=1e-6)


def test_extract_sequence_maps_resnum_to_one_letter_code(mock_pdb_path: Path) -> None:
    structure = load_structure(mock_pdb_path)
    sequence = extract_sequence(structure, chain_id="A")
    assert sequence == {28: "A", 29: "G", 30: "S"}


def test_load_structure_rejects_unsupported_extension(tmp_path: Path) -> None:
    bogus = tmp_path / "structure.xyz"
    bogus.write_text("not a structure")
    with pytest.raises(ValueError):
        load_structure(bogus)
