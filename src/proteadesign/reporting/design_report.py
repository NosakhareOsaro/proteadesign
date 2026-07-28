"""Per-design markdown report generation.

Generates one small markdown summary per candidate row (schema:
proteadesign.reporting.schema.CandidateRow), reusable across Phase 2
(de novo scaffolds) and Phase 3 (antibody CDRs) since they share a
candidate schema. Pure string templating from already-computed scores —
never computes or fabricates a score itself.
"""

from __future__ import annotations

from pathlib import Path

from proteadesign.reporting.schema import CandidateRow


def _fmt(value: float | None, precision: int = 3) -> str:
    return "not computed" if value is None else f"{value:.{precision}f}"


def generate_design_report(candidate: CandidateRow) -> str:
    """Render a single candidate's scores as a markdown report."""
    lines = [
        f"# Design report: {candidate.design_id}",
        "",
        f"- **Paradigm**: {candidate.paradigm}",
        f"- **Hotspot region**: {candidate.hotspot_region}",
        f"- **Source method**: {candidate.source_method}",
        f"- **Status**: {candidate.status}",
        "",
        "## Sequence",
        "",
        f"```\n{candidate.sequence}\n```",
        "",
        "## Scores",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| ESM-2 pseudo-perplexity ({candidate.esm2_model}) | {_fmt(candidate.esm2_pseudo_perplexity)} |",
        f"| Net charge (pH 7.4) | {_fmt(candidate.net_charge_ph7)} |",
        f"| GRAVY hydrophobicity | {_fmt(candidate.gravy_hydrophobicity)} |",
        f"| Aggregation propensity (heuristic) | {_fmt(candidate.aggregation_propensity)} |",
        f"| ColabFold pLDDT | {_fmt(candidate.colabfold_plddt)} |",
        f"| ColabFold ipTM | {_fmt(candidate.colabfold_iptm)} |",
    ]
    if candidate.notes:
        lines += ["", "## Notes", "", candidate.notes]
    return "\n".join(lines) + "\n"


def write_design_reports(candidates: list[CandidateRow], out_dir: Path) -> list[Path]:
    """Write one markdown report per candidate to out_dir/<design_id>.md."""
    out_dir.mkdir(parents=True, exist_ok=True)
    paths = []
    for candidate in candidates:
        path = out_dir / f"{candidate.design_id}.md"
        path.write_text(generate_design_report(candidate))
        paths.append(path)
    return paths
