# Data

No raw data files are committed to this repository (see `.gitignore`). This
directory documents provenance and holds regeneration scripts only.

## Provenance (filled in as each phase sources data)

| Dataset | Source | License / terms | Retrieved by |
|---|---|---|---|
| CLDN18.2 structure | AlphaFold Protein Structure Database, entry AF-P56856-2-F1 (UniProt P56856-2, model v6). No experimental PDB structure of CLDN18.2 exists publicly as of 2026-07-28 (checked via RCSB PDB search) — see `docs/methodology.md` Phase 1 for the pLDDT confidence breakdown. | CC-BY-4.0 | `data/scripts/download_target_structures.py` (Phase 1) |

Further rows (RFdiffusion/ProteinMPNN outputs, ColabFold MSAs, antibody
germline references, immunogenicity model inputs) are added as the
corresponding phase is implemented, each with its own source and license.

## Scripts

`data/scripts/` contains one documented, re-runnable script per external
dataset — no manually-downloaded, undocumented files. Each script is
idempotent and safe to re-run; outputs land under `data/raw/` or
`data/external/`, which are gitignored.

## Regenerating data

Once a phase's download script exists, it is run as:

```bash
python -m data.scripts.<script_name>
```

with exact invocations documented in the corresponding phase section of
`docs/methodology.md`.
