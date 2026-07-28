"""smina (AutoDock Vina-compatible) docking wrapper and CLI.

Run `python -m proteadesign.structure.dock --help` for usage. See
docs/adr/0002-tooling-stack.md for why smina is used in place of AutoDock
Vina on this platform, and docs/methodology.md (Phase 1) for the docking
protocol and what the resulting baseline scores do and do not represent.
"""

from __future__ import annotations

import csv
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

import click


@dataclass(frozen=True)
class DockingPose:
    mode: int
    affinity_kcal_mol: float
    rmsd_lower_bound: float
    rmsd_upper_bound: float


_POSE_LINE_RE = re.compile(
    r"^\s*(?P<mode>\d+)\s+(?P<affinity>-?\d+\.?\d*)\s+(?P<rmsd_lb>\d+\.?\d*)\s+(?P<rmsd_ub>\d+\.?\d*)\s*$"
)


def parse_smina_log(log_text: str) -> list[DockingPose]:
    """Parse smina/Vina-format docking-result log text into DockingPose rows.

    smina and AutoDock Vina share the same result-table log format:

        mode |   affinity | dist from best mode
             | (kcal/mol) | rmsd l.b.| rmsd u.b.
        -----+------------+----------+----------
           1       -5.2      0.000      0.000
           2       -4.9      1.831      2.318

    Pure string parsing — no docking engine required, so this is testable
    in CI against a fixed sample log.
    """
    poses: list[DockingPose] = []
    for line in log_text.splitlines():
        match = _POSE_LINE_RE.match(line)
        if match is None:
            continue
        poses.append(
            DockingPose(
                mode=int(match.group("mode")),
                affinity_kcal_mol=float(match.group("affinity")),
                rmsd_lower_bound=float(match.group("rmsd_lb")),
                rmsd_upper_bound=float(match.group("rmsd_ub")),
            )
        )
    return poses


def run_smina(
    receptor_pdbqt: Path,
    ligand_pdbqt: Path,
    center: tuple[float, float, float],
    box_size: tuple[float, float, float] = (20.0, 20.0, 20.0),
    exhaustiveness: int = 8,
    seed: int = 42,
    out_poses_pdbqt: Path | None = None,
    smina_binary: str = "smina",
) -> list[DockingPose]:
    """Run smina and return parsed docking poses.

    Requires the `smina` binary on PATH (installed via environment.yml,
    not a pip extra — see docs/adr/0002-tooling-stack.md). Not exercised
    in CI; covered there only via parse_smina_log's pure-parsing tests.
    """
    cmd = [
        smina_binary,
        "--receptor",
        str(receptor_pdbqt),
        "--ligand",
        str(ligand_pdbqt),
        "--center_x",
        str(center[0]),
        "--center_y",
        str(center[1]),
        "--center_z",
        str(center[2]),
        "--size_x",
        str(box_size[0]),
        "--size_y",
        str(box_size[1]),
        "--size_z",
        str(box_size[2]),
        "--exhaustiveness",
        str(exhaustiveness),
        "--seed",
        str(seed),
    ]
    if out_poses_pdbqt is not None:
        cmd += ["--out", str(out_poses_pdbqt)]

    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return parse_smina_log(result.stdout)


def write_docking_results_csv(
    rows: list[dict[str, object]],
    out_csv: Path,
) -> Path:
    """Write docking baseline rows to CSV with a fixed, documented schema."""
    fieldnames = [
        "ligand_name",
        "ligand_smiles",
        "receptor_source",
        "docking_region",
        "mode",
        "affinity_kcal_mol",
        "rmsd_lower_bound",
        "rmsd_upper_bound",
    ]
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)
    return out_csv


@click.group()
def main() -> None:
    """AutoDock Vina-compatible (smina) docking utilities for CLDN18.2."""


@main.command("run")
@click.option(
    "--receptor", "receptor_pdbqt", required=True, type=click.Path(exists=True, path_type=Path)
)
@click.option(
    "--ligand", "ligand_pdbqt", required=True, type=click.Path(exists=True, path_type=Path)
)
@click.option("--center-x", type=float, required=True)
@click.option("--center-y", type=float, required=True)
@click.option("--center-z", type=float, required=True)
@click.option(
    "--box-size",
    type=float,
    default=20.0,
    show_default=True,
    help="Cubic search-box edge length (Angstroms).",
)
@click.option("--exhaustiveness", type=int, default=8, show_default=True)
@click.option("--out-csv", type=click.Path(path_type=Path), required=True)
@click.option("--ligand-name", default="ligand", show_default=True)
def run_command(
    receptor_pdbqt: Path,
    ligand_pdbqt: Path,
    center_x: float,
    center_y: float,
    center_z: float,
    box_size: float,
    exhaustiveness: int,
    out_csv: Path,
    ligand_name: str,
) -> None:
    """Dock one ligand PDBQT against one receptor PDBQT and save results."""
    poses = run_smina(
        receptor_pdbqt=receptor_pdbqt,
        ligand_pdbqt=ligand_pdbqt,
        center=(center_x, center_y, center_z),
        box_size=(box_size, box_size, box_size),
        exhaustiveness=exhaustiveness,
    )
    rows: list[dict[str, object]] = [
        {
            "ligand_name": ligand_name,
            "ligand_smiles": "",
            "receptor_source": str(receptor_pdbqt),
            "docking_region": f"center=({center_x},{center_y},{center_z})",
            "mode": pose.mode,
            "affinity_kcal_mol": pose.affinity_kcal_mol,
            "rmsd_lower_bound": pose.rmsd_lower_bound,
            "rmsd_upper_bound": pose.rmsd_upper_bound,
        }
        for pose in poses
    ]
    write_docking_results_csv(rows, out_csv)
    click.echo(f"Wrote {len(rows)} poses to {out_csv}")


if __name__ == "__main__":
    main()
