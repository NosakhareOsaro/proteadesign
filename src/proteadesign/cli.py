"""Top-level CLI entry point (`proteadesign --help`).

Subcommands are registered per phase as their modules are implemented
(e.g. `proteadesign dock`, `proteadesign design`); the group is scaffolded
now so the package installs with a working entry point from Phase 0 onward.
"""

import click

from proteadesign import __version__


@click.group()
@click.version_option(version=__version__, prog_name="proteadesign")
def main() -> None:
    """ProteaDesign: dual-paradigm CLDN18.2 binder design and evaluation."""


if __name__ == "__main__":
    main()
