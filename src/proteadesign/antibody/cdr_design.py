"""CDR-H3 diversification via AbLang2 masked-language-model infilling.

Actually runs locally on CPU (small paired antibody LM, `ablang2-paired`;
Olsen et al.) — unlike RFdiffusion in Phase 2, there is no GPU dependency
here, consistent with docs/adr/0002-tooling-stack.md.

**Methodological limitation, disclosed explicitly**: this is NOT
structure/epitope-conditioned design. AbLang2 infills masked CDR-H3
positions using only antibody-sequence context (the surrounding
framework), with no knowledge of the CLDN18.2 EC1 target structure —
unlike RFdiffusion, which explicitly diffuses against hotspot residues on
the target. Epitope relevance of a candidate is therefore assessed only
downstream, via ESM-2 pseudo-perplexity/developability scoring (the same
as Phase 2), not baked into generation itself. This asymmetry between the
two design paradigms is itself a discussion point for Phase 6, not a bug
to be silently smoothed over — see docs/methodology.md, Phase 3.

AbLang2's `restore()` method fills masked ('*') positions with each
position's single most likely residue (argmax) given the unmasked
context — it is deterministic per input, not a sampler. To get candidate
diversity, this module masks a different random subset of CDR-H3
positions per candidate (seeded, so the *selection* of what to mask is
reproducible even though the underlying model call is a black box); a
different unmasked context around each masked position yields a
different infilled residue.
"""

from __future__ import annotations

import random
from dataclasses import dataclass

from proteadesign.antibody.framework import (
    HEAVY_CDR3_SPAN,
    HEAVY_CHAIN,
    LIGHT_CHAIN,
    CDRSpan,
)

DEFAULT_MODEL_NAME = "ablang2-paired"


def select_mask_positions(span: CDRSpan, fraction_masked: float, seed: int) -> list[int]:
    """Pick a reproducible random subset of positions within `span` to mask."""
    if not 0.0 < fraction_masked <= 1.0:
        raise ValueError(f"fraction_masked must be in (0, 1], got {fraction_masked}")
    span_length = span.end - span.start
    num_masked = max(1, round(fraction_masked * span_length))
    rng = random.Random(seed)
    return sorted(rng.sample(range(span.start, span.end), k=num_masked))


def apply_mask(sequence: str, positions: list[int], mask_char: str = "*") -> str:
    """Replace `positions` in `sequence` with `mask_char`."""
    chars = list(sequence)
    for p in positions:
        chars[p] = mask_char
    return "".join(chars)


@dataclass(frozen=True)
class CDR3Candidate:
    candidate_id: str
    heavy_chain: str
    light_chain: str
    cdr_h3: str
    seed: int
    fraction_masked: float


def generate_cdr3_candidates(
    num_candidates: int,
    fraction_masked_range: tuple[float, float] = (0.5, 1.0),
    seed: int = 42,
    heavy_chain: str = HEAVY_CHAIN,
    light_chain: str = LIGHT_CHAIN,
    heavy_cdr3_span: CDRSpan = HEAVY_CDR3_SPAN,
) -> list[CDR3Candidate]:
    """Generate CDR-H3 candidates via partial-masking + AbLang2 restoration.

    Lazily imports ablang2 so importing this module doesn't require it.
    Not exercised in CI (model download required); the pure masking logic
    above (select_mask_positions/apply_mask) IS covered there.
    """
    import ablang2

    model = ablang2.pretrained(
        model_to_use=DEFAULT_MODEL_NAME, random_init=False, ncpu=1, device="cpu"
    )

    candidates: list[CDR3Candidate] = []
    seen_cdr3: set[str] = set()
    rng = random.Random(seed)

    trial = 0
    while len(candidates) < num_candidates and trial < num_candidates * 5:
        trial_seed = seed + trial
        trial += 1
        fraction_masked = rng.uniform(*fraction_masked_range)
        positions = select_mask_positions(heavy_cdr3_span, fraction_masked, trial_seed)
        masked_heavy = apply_mask(heavy_chain, positions)

        paired_input = f"{masked_heavy}|{light_chain}"
        restored = model.restore([paired_input], align=False)[0]
        restored_heavy = restored.split("|")[0]
        restored_cdr3 = restored_heavy[heavy_cdr3_span.start : heavy_cdr3_span.end]

        if restored_cdr3 in seen_cdr3:
            continue
        seen_cdr3.add(restored_cdr3)

        candidates.append(
            CDR3Candidate(
                candidate_id=f"cdr3-{len(candidates):03d}",
                heavy_chain=restored_heavy,
                light_chain=light_chain,
                cdr_h3=restored_cdr3,
                seed=trial_seed,
                fraction_masked=fraction_masked,
            )
        )

    return candidates
