"""CLDN18.2 structure loading, topology annotation, and pLDDT-based QC.

Topology source (transmembrane helix and extracellular-loop residue
ranges below): UniProt accession P56856 (gene CLDN18, human), TRANSMEM and
TOPO_DOM feature annotations, retrieved via the UniProt REST API on
2026-07-28. Residue numbering is identical between isoform 1 (P56856-1,
CLDN18.1) and isoform 2 (P56856-2, CLDN18.2) because the isoforms differ by
a same-length N-terminal substitution (residues 1-69), not an indel.

The EXTRACELLULAR_DOMAINS ranges below are used in Phase 1 only to define a
broad extracellular-facing docking search region for the AutoDock
Vina/smina baseline — they are deliberately NOT used as RFdiffusion hotspot
residues. That is a Phase 2 decision gated on the NEEDS-VERIFICATION flag
in docs/adr/0001-target-and-dual-paradigm-comparison.md and
docs/methodology.md, which covers the finer-grained claim (which residues
specifically differ between CLDN18.1/CLDN18.2, and their precise
implication for epitope/hotspot choice) that this module does not make.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from Bio.PDB.Structure import Structure

#: (start, end) inclusive residue ranges, 1-indexed, source: UniProt P56856.
TRANSMEMBRANE_HELICES: tuple[tuple[int, int], ...] = (
    (7, 27),
    (81, 101),
    (123, 143),
    (175, 195),
)

#: Extracellular topological domains, source: UniProt P56856.
#: EC1 sits between TM1 and TM2; EC2 sits between TM3 and TM4.
EXTRACELLULAR_DOMAINS: dict[str, tuple[int, int]] = {
    "EC1": (28, 80),
    "EC2": (144, 174),
}


@dataclass(frozen=True)
class ResiduePLDDT:
    """Per-residue AlphaFold confidence, read from the B-factor column."""

    chain_id: str
    res_seq: int
    plddt: float


def load_structure(path: Path) -> Structure:
    """Parse a PDB or mmCIF file into a Biopython Structure.

    File format is inferred from the extension (.pdb/.ent -> PDBParser,
    .cif -> MMCIFParser); AlphaFold DB structures are typically distributed
    in both formats.
    """
    suffix = path.suffix.lower()
    structure_id = path.stem

    if suffix in {".pdb", ".ent"}:
        from Bio.PDB.PDBParser import PDBParser

        parser = PDBParser(QUIET=True)
        return parser.get_structure(structure_id, str(path))
    if suffix == ".cif":
        from Bio.PDB.MMCIFParser import MMCIFParser

        mmcif_parser = MMCIFParser(QUIET=True)
        return mmcif_parser.get_structure(structure_id, str(path))
    raise ValueError(f"Unsupported structure file extension: {suffix!r} ({path})")


def extract_plddt(structure: Structure, chain_id: str, model_index: int = 0) -> list[ResiduePLDDT]:
    """Read per-residue pLDDT from the B-factor field.

    AlphaFold DB structures store per-residue pLDDT (0-100) in the B-factor
    column of every atom in that residue; this reads it from each
    residue's first atom.
    """
    chain = structure[model_index][chain_id]
    result: list[ResiduePLDDT] = []
    for residue in chain:
        if not residue.id[0] == " ":  # skip heteroatoms/waters
            continue
        first_atom = next(iter(residue.get_atoms()))
        result.append(
            ResiduePLDDT(
                chain_id=chain_id, res_seq=residue.id[1], plddt=float(first_atom.get_bfactor())
            )
        )
    return result


def mean_plddt_for_region(plddts: list[ResiduePLDDT], start: int, end: int) -> float:
    """Mean pLDDT over an inclusive 1-indexed residue range."""
    region = [r.plddt for r in plddts if start <= r.res_seq <= end]
    if not region:
        raise ValueError(f"No residues found in range [{start}, {end}]")
    return sum(region) / len(region)


def region_ca_centroid(
    structure: Structure, chain_id: str, start: int, end: int, model_index: int = 0
) -> tuple[float, float, float]:
    """Centroid of C-alpha coordinates over an inclusive residue range.

    Used in Phase 1 to derive a docking search-box center for a named
    extracellular region; not a claim about a binding hotspot.
    """
    chain = structure[model_index][chain_id]
    coords = [
        residue["CA"].get_coord()
        for residue in chain
        if residue.id[0] == " " and start <= residue.id[1] <= end and "CA" in residue
    ]
    if not coords:
        raise ValueError(f"No CA atoms found in range [{start}, {end}] of chain {chain_id}")
    x = sum(c[0] for c in coords) / len(coords)
    y = sum(c[1] for c in coords) / len(coords)
    z = sum(c[2] for c in coords) / len(coords)
    return (float(x), float(y), float(z))
