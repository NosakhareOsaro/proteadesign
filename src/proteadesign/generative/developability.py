"""Sequence-based developability heuristics: net charge, hydrophobicity,
aggregation propensity.

Unlike the RFdiffusion/ProteinMPNN/ColabFold modules, everything here is
pure sequence math with no external tool or GPU dependency — it is
genuinely computed, not a documented-but-unexecuted contract, and is
covered by real unit tests in CI.

Net charge: Henderson-Hasselbalch summation over ionizable side chains
plus N-/C-termini, using the EMBOSS `iep` default pKa scale (the same
scale used by EMBOSS's isoelectric-point/charge calculator, itself a
standard bioinformatics reference implementation).

Hydrophobicity: Kyte & Doolittle (1982) hydropathy scale, averaged over
the sequence (GRAVY score) — the same definition used by ExPASy ProtParam.

Aggregation propensity: NOT a reimplementation of TANGO/Zyggregator/
AGGRESCAN (not available in this environment) — a simplified,
literature-motivated heuristic that flags sliding windows of high mean
hydrophobicity as candidate aggregation-prone regions (APRs), per the
general sequence-based APR concept surveyed in Rousseau et al. (2006,
"Protein aggregation and amyloidosis: confusion of the kinds?"). Labelled
explicitly as a heuristic, not a validated predictor.
"""

from __future__ import annotations

from dataclasses import dataclass

# EMBOSS `iep` default pKa scale.
_PKA_ACIDIC: dict[str, float] = {"D": 3.9, "E": 4.1, "C": 8.5, "Y": 10.1}
_PKA_BASIC: dict[str, float] = {"K": 10.8, "R": 12.5, "H": 6.5}
_PKA_NTERM = 8.6
_PKA_CTERM = 3.6

# Kyte & Doolittle (1982) hydropathy scale.
KYTE_DOOLITTLE: dict[str, float] = {
    "A": 1.8,
    "R": -4.5,
    "N": -3.5,
    "D": -3.5,
    "C": 2.5,
    "Q": -3.5,
    "E": -3.5,
    "G": -0.4,
    "H": -3.2,
    "I": 4.5,
    "L": 3.8,
    "K": -3.9,
    "M": 1.9,
    "F": 2.8,
    "P": -1.6,
    "S": -0.8,
    "T": -0.7,
    "W": -0.9,
    "Y": -1.3,
    "V": 4.2,
}


def net_charge_ph(sequence: str, ph: float = 7.4) -> float:
    """Approximate net charge at a given pH via Henderson-Hasselbalch
    summation over ionizable groups (EMBOSS iep pKa scale).
    """
    if not sequence:
        raise ValueError("sequence must be non-empty")

    charge = 0.0
    # N-terminus and C-terminus (basic and acidic respectively).
    charge += 1.0 / (1.0 + 10 ** (ph - _PKA_NTERM))
    charge -= 1.0 / (1.0 + 10 ** (_PKA_CTERM - ph))

    for aa in sequence:
        if aa in _PKA_ACIDIC:
            charge -= 1.0 / (1.0 + 10 ** (_PKA_ACIDIC[aa] - ph))
        elif aa in _PKA_BASIC:
            charge += 1.0 / (1.0 + 10 ** (ph - _PKA_BASIC[aa]))
    return charge


def gravy_hydrophobicity(sequence: str) -> float:
    """Grand average of hydropathy (GRAVY): mean Kyte-Doolittle score."""
    if not sequence:
        raise ValueError("sequence must be non-empty")
    scores = [KYTE_DOOLITTLE[aa] for aa in sequence]
    return sum(scores) / len(scores)


@dataclass(frozen=True)
class AggregationHeuristicResult:
    fraction_high_hydrophobicity_windows: float
    num_windows: int
    window_size: int
    threshold: float


def aggregation_propensity(
    sequence: str, window_size: int = 5, threshold: float = 1.0
) -> AggregationHeuristicResult:
    """Fraction of `window_size`-residue sliding windows whose mean
    Kyte-Doolittle hydropathy exceeds `threshold` — a simplified
    aggregation-prone-region (APR) heuristic. See module docstring for
    the explicit disclaimer that this is not TANGO/Zyggregator/AGGRESCAN.
    """
    if len(sequence) < window_size:
        raise ValueError(f"sequence shorter than window_size ({len(sequence)} < {window_size})")

    num_windows = len(sequence) - window_size + 1
    high_hydrophobicity_count = 0
    for i in range(num_windows):
        window = sequence[i : i + window_size]
        mean_hydropathy = sum(KYTE_DOOLITTLE[aa] for aa in window) / window_size
        if mean_hydropathy > threshold:
            high_hydrophobicity_count += 1

    return AggregationHeuristicResult(
        fraction_high_hydrophobicity_windows=high_hydrophobicity_count / num_windows,
        num_windows=num_windows,
        window_size=window_size,
        threshold=threshold,
    )
