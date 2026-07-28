"""CLDN18.2 hotspot residue definitions for Phase 2/3 design.

Source: CLDN18.2 antibody patent literature (Astellas/Ganymed, US11713346,
US9433675), cross-referenced against the Phase 1 AlphaFold DB model's
per-residue pLDDT (see docs/methodology.md, Phase 1). See ADR-0001 for the
full verification record and hotspot-selection rationale — summarised
here as two converging reasons EC1 is primary: (1) higher structural
confidence in our model (pLDDT ~77 vs EC2's ~64), and (2) it is the region
existing CLDN18.2-selective therapeutic antibodies predominantly target.
"""

from __future__ import annotations

from dataclasses import dataclass

#: Patent-cited EC1 epitope range (residues 29-78) — PRIMARY hotspot region
#: for Phase 2 RFdiffusion scaffold generation and Phase 3 antibody CDR
#: design. Narrower than the UniProt TOPO_DOM range (28-80) used for the
#: Phase 1 structural/docking analysis; see ADR-0001.
EC1_PRIMARY_HOTSPOT: tuple[int, int] = (29, 78)

#: Patent-cited EC2 epitope range (residues 140-180) — SECONDARY/exploratory
#: only. Lower structural confidence (Phase 1 mean pLDDT ~64, "Low" band)
#: is an explicit, disclosed limitation on any EC2-targeted design.
EC2_SECONDARY_HOTSPOT: tuple[int, int] = (140, 180)


@dataclass(frozen=True)
class HotspotRegion:
    name: str
    start: int
    end: int
    priority: str  # "primary" or "secondary"
    rationale: str


HOTSPOT_REGIONS: tuple[HotspotRegion, ...] = (
    HotspotRegion(
        name="EC1",
        start=EC1_PRIMARY_HOTSPOT[0],
        end=EC1_PRIMARY_HOTSPOT[1],
        priority="primary",
        rationale=(
            "Higher Phase 1 structural confidence (mean pLDDT ~77 vs EC2's ~64) "
            "and the epitope region existing CLDN18.2-selective therapeutic "
            "antibodies predominantly target (patent literature, ADR-0001)."
        ),
    ),
    HotspotRegion(
        name="EC2",
        start=EC2_SECONDARY_HOTSPOT[0],
        end=EC2_SECONDARY_HOTSPOT[1],
        priority="secondary",
        rationale=(
            "Retained as exploratory only: lower Phase 1 structural confidence "
            "(mean pLDDT ~64, AlphaFold 'Low' band) is an explicit, disclosed "
            "limitation on any EC2-targeted design (ADR-0001)."
        ),
    ),
)


def get_hotspot_sequence(chain_sequence: dict[int, str], region: HotspotRegion) -> str:
    """Extract the 1-letter-code sequence for a hotspot region's residue range.

    `chain_sequence` maps residue number -> 1-letter amino acid code (as
    produced by proteadesign.structure.target parsing utilities).
    """
    missing = [i for i in range(region.start, region.end + 1) if i not in chain_sequence]
    if missing:
        raise ValueError(
            f"Chain sequence missing residues {missing} required for region {region.name!r}"
        )
    return "".join(chain_sequence[i] for i in range(region.start, region.end + 1))
