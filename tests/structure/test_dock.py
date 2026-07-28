"""Unit tests for proteadesign.structure.dock — parsing/CLI only, no smina binary required."""

from __future__ import annotations

from pathlib import Path

from click.testing import CliRunner

from proteadesign.structure.dock import (
    DockingPose,
    main,
    parse_smina_log,
    write_docking_results_csv,
)

SAMPLE_SMINA_LOG = """\
smina fake header text
mode |   affinity | dist from best mode
     | (kcal/mol) | rmsd l.b.| rmsd u.b.
-----+------------+----------+----------
   1        -5.2      0.000      0.000
   2        -4.9      1.831      2.318
   3        -4.1      2.402      3.905
"""


def test_parse_smina_log_extracts_all_poses() -> None:
    poses = parse_smina_log(SAMPLE_SMINA_LOG)
    assert poses == [
        DockingPose(mode=1, affinity_kcal_mol=-5.2, rmsd_lower_bound=0.0, rmsd_upper_bound=0.0),
        DockingPose(mode=2, affinity_kcal_mol=-4.9, rmsd_lower_bound=1.831, rmsd_upper_bound=2.318),
        DockingPose(mode=3, affinity_kcal_mol=-4.1, rmsd_lower_bound=2.402, rmsd_upper_bound=3.905),
    ]


def test_parse_smina_log_empty_text_returns_empty_list() -> None:
    assert parse_smina_log("no matches here") == []


def test_write_docking_results_csv(tmp_path: Path) -> None:
    out_csv = tmp_path / "results.csv"
    rows = [
        {
            "ligand_name": "benzene",
            "ligand_smiles": "c1ccccc1",
            "receptor_source": "AF-P56856-2-F1",
            "docking_region": "center=(0,0,0)",
            "mode": 1,
            "affinity_kcal_mol": -3.5,
            "rmsd_lower_bound": 0.0,
            "rmsd_upper_bound": 0.0,
        }
    ]
    write_docking_results_csv(rows, out_csv)
    content = out_csv.read_text()
    assert "ligand_name" in content.splitlines()[0]
    assert "benzene" in content


def test_cli_help_works_without_smina_installed() -> None:
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "docking" in result.output.lower()


def test_cli_run_help_works() -> None:
    result = CliRunner().invoke(main, ["run", "--help"])
    assert result.exit_code == 0
    assert "--receptor" in result.output
