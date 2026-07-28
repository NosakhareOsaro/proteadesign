"""Unit tests for the ProteinMPNN CLI-contract builder (no ProteinMPNN install required)."""

from __future__ import annotations

from pathlib import Path

from proteadesign.generative.proteinmpnn import build_proteinmpnn_command


def test_build_proteinmpnn_command_includes_expected_flags() -> None:
    cmd = build_proteinmpnn_command(
        backbone_pdb_dir=Path("backbones/"),
        out_folder=Path("out/"),
        chains_to_design="A",
        num_seq_per_target=8,
        sampling_temp=0.1,
        seed=42,
    )
    joined = " ".join(cmd)
    assert "--pdb_path backbones" in joined
    assert "--num_seq_per_target 8" in joined
    assert "--sampling_temp 0.1" in joined
    assert "--seed 42" in joined
