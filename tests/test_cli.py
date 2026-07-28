"""CLI smoke tests: `proteadesign --help` and `--version` must work with no
GPU/network dependency, per CONTRIBUTING.md's CI constraints."""

from click.testing import CliRunner

from proteadesign.cli import main


def test_help_exits_cleanly() -> None:
    result = CliRunner().invoke(main, ["--help"])
    assert result.exit_code == 0
    assert "ProteaDesign" in result.output


def test_version_flag_reports_package_version() -> None:
    result = CliRunner().invoke(main, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output
