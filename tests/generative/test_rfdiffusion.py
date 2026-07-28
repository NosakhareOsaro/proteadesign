"""Unit tests for the RFdiffusion CLI-contract builder (no GPU/RFdiffusion required)."""

from __future__ import annotations

from pathlib import Path

import pytest

from proteadesign.generative.rfdiffusion import build_rfdiffusion_command


def test_build_rfdiffusion_command_includes_hotspots_and_contig() -> None:
    cmd = build_rfdiffusion_command(
        input_pdb=Path("target.pdb"),
        output_prefix=Path("out/design"),
        target_chain="A",
        hotspot_residues=[32, 45, 60],
        binder_length_range=(60, 100),
        num_designs=10,
    )
    joined = " ".join(cmd)
    assert "ppi.hotspot_res=[A32,A45,A60]" in joined
    assert "contigmap.contigs=[A1-60/0 60-100]" in joined
    assert "inference.num_designs=10" in joined
    assert "inference.input_pdb=target.pdb" in joined


def test_build_rfdiffusion_command_raises_on_empty_hotspots() -> None:
    with pytest.raises(ValueError):
        build_rfdiffusion_command(
            input_pdb=Path("target.pdb"),
            output_prefix=Path("out/design"),
            target_chain="A",
            hotspot_residues=[],
        )
