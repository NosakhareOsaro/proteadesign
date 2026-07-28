"""CLI smoke tests: `python -m proteadesign.antibody.cli --help` must work
without ablang2/peptides installed, since the generate command only
imports them lazily inside its body."""

from __future__ import annotations

from click.testing import CliRunner

from proteadesign.antibody.cli import main


def test_help_exits_cleanly() -> None:
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "antibody-format" in result.output.lower()


def test_generate_help_exits_cleanly() -> None:
    result = CliRunner().invoke(main, ["generate", "--help"])
    assert result.exit_code == 0
    assert "--num-candidates" in result.output
