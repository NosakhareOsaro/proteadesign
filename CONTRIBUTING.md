# Contributing

ProteaDesign is currently a solo-authored research/portfolio project, but it is
developed with the workflow discipline of a team project so that the codebase
stays defensible, reproducible, and easy to hand off or extend later.

## Development workflow

1. **Environment**: create the conda environment and install the package in
   editable mode.

   ```bash
   make setup
   conda activate proteadesign
   ```

2. **Branching**: work happens directly on short-lived local branches off
   `main`. Each branch scopes to a single phase or feature (e.g.
   `phase1-docking`, `phase4-mmgbsa`).

3. **Commits**: use [Conventional Commits](https://www.conventionalcommits.org/):
   `feat:`, `fix:`, `docs:`, `test:`, `chore:`, `refactor:`, `ci:`, `perf:`.
   Each commit is atomic and scoped to one logical change. Commit bodies
   explain *why* a change was made (design rationale, trade-off, bug root
   cause), not just what changed — the diff already shows that.

4. **Before committing**:

   ```bash
   make lint       # ruff + black --check
   make typecheck  # mypy
   make test       # pytest, with coverage
   ```

   CI runs the same checks on every push and pull request via
   `.github/workflows/ci.yml`.

5. **Documentation-first**: any new module is preceded by (or accompanied by)
   an update to the relevant doc — a README section, an ADR under
   `docs/adr/`, or module/function docstrings — describing the design
   decision and its rationale before or alongside the implementation.

6. **No committed data or model weights**: raw structures, MSAs, model
   checkpoints, and trajectory files are never committed. `data/scripts/`
   contains documented download/regeneration scripts instead; `.gitignore`
   enforces this at the directory level.

7. **Reproducibility**: any number that appears in `results/`, the README, or
   `reports/` must be produced by a script or notebook in this repository,
   with pinned dependency versions and a fixed seed where randomness is
   involved. If a full-scale run is too compute-heavy to execute in this
   environment, the reduced-scale substitute that *was* actually run is
   documented alongside an explanation of how it would scale up.

## Code style

- Python 3.10/3.11, type-annotated (`mypy --strict`-adjacent config in
  `pyproject.toml`), formatted with `black`, linted with `ruff`.
- Business logic lives in `src/proteadesign/`; `notebooks/` is for
  exploration only and must not be the sole home of any logic used to
  produce a committed result.
- Unit tests (`tests/`) must not require network access or a GPU — external
  tools (Vina, RFdiffusion, AlphaFold, OpenMM) are wrapped behind small,
  mockable interfaces so their orchestration logic can be tested with small
  synthetic/mock structures.
