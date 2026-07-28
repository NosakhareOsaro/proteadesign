"""Unit tests for the ColabFold CLI-contract builder (no ColabFold install required)."""

from __future__ import annotations

from pathlib import Path

from proteadesign.generative.colabfold import build_colabfold_command


def test_build_colabfold_command_includes_expected_flags() -> None:
    cmd = build_colabfold_command(
        input_fasta=Path("candidates.fasta"),
        output_dir=Path("out/"),
        num_models=1,
        num_recycles=3,
    )
    joined = " ".join(cmd)
    assert cmd[0] == "colabfold_batch"
    assert "candidates.fasta" in joined
    assert "--num-models 1" in joined
    assert "--num-recycle 3" in joined
