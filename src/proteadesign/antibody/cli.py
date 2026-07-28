"""CLI for Phase 3 antibody-format design.

Run `python -m proteadesign.antibody.cli --help`. Unlike
proteadesign.structure.dock, the `generate` command here is fully
CPU-feasible and genuinely runnable end-to-end (AbLang2 + IEDB API +
peptides) — see docs/methodology.md, Phase 3.
"""

from __future__ import annotations

from pathlib import Path

import click


@click.group()
def main() -> None:
    """Phase 3: antibody-format CDR design and scoring for CLDN18.2."""


@main.command("generate")
@click.option("--num-candidates", type=int, default=5, show_default=True)
@click.option("--seed", type=int, default=42, show_default=True)
@click.option(
    "--out-csv",
    type=click.Path(path_type=Path),
    default=Path("results/phase3_antibody_candidates.csv"),
    show_default=True,
)
@click.option(
    "--design-reports-dir",
    type=click.Path(path_type=Path),
    default=Path("results/phase3_design_reports"),
    show_default=True,
)
def generate_command(
    num_candidates: int, seed: int, out_csv: Path, design_reports_dir: Path
) -> None:
    """Generate CDR-H3 candidates (AbLang2), score them (ESM-2 + IEDB +
    peptides), and write results/phase3_antibody_candidates.csv.
    """
    from proteadesign.antibody.cdr_design import generate_cdr3_candidates
    from proteadesign.antibody.framework import CDR_H3, HEAVY_CDR3_SPAN, HEAVY_CHAIN
    from proteadesign.antibody.scorecard import score_cdr3_sequence
    from proteadesign.reporting.design_report import write_design_reports
    from proteadesign.reporting.schema import write_candidates_csv

    rows = []

    wt_scored = score_cdr3_sequence(
        design_id="wt-ref-CDR_H3",
        cdr_h3_sequence=CDR_H3,
        heavy_chain_context=HEAVY_CHAIN,
        cdr3_span_in_context=HEAVY_CDR3_SPAN,
        source_method="wild_type_reference",
    )
    rows.append(wt_scored.candidate_row)
    click.echo(f"Scored wild-type reference CDR-H3: {wt_scored.candidate_row.status}")

    candidates = generate_cdr3_candidates(num_candidates=num_candidates, seed=seed)
    for candidate in candidates:
        scored = score_cdr3_sequence(
            design_id=candidate.candidate_id,
            cdr_h3_sequence=candidate.cdr_h3,
            heavy_chain_context=candidate.heavy_chain,
            cdr3_span_in_context=HEAVY_CDR3_SPAN,
            source_method="ablang2_cdr_h3_masked_infilling",
        )
        rows.append(scored.candidate_row)
        click.echo(f"{candidate.candidate_id}: {candidate.cdr_h3} -> {scored.candidate_row.status}")

    write_candidates_csv(rows, out_csv)
    write_design_reports(rows, design_reports_dir)
    click.echo(f"Wrote {len(rows)} rows to {out_csv}")


if __name__ == "__main__":
    main()
