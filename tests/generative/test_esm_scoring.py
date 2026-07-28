"""Unit tests for the pure aggregation step of proteadesign.generative.esm_scoring.

Does NOT load a real ESM-2 model (no network/GPU in CI) — that path is
exercised manually/locally; see docs/methodology.md, Phase 2.
"""

from __future__ import annotations

import math

import pytest

from proteadesign.generative.esm_scoring import _aggregate_log_probs


def test_aggregate_log_probs_computes_pseudo_perplexity() -> None:
    # Uniform log-prob of -1.0 per position -> pseudo-perplexity = exp(1.0)
    result = _aggregate_log_probs("AAA", "test-model", [-1.0, -1.0, -1.0])
    assert result.mean_log_prob == pytest.approx(-1.0)
    assert result.pseudo_perplexity == pytest.approx(math.exp(1.0))


def test_aggregate_log_probs_lower_confidence_gives_higher_perplexity() -> None:
    confident = _aggregate_log_probs("AA", "m", [-0.1, -0.1])
    uncertain = _aggregate_log_probs("AA", "m", [-3.0, -3.0])
    assert confident.pseudo_perplexity < uncertain.pseudo_perplexity


def test_aggregate_log_probs_raises_on_length_mismatch() -> None:
    with pytest.raises(ValueError):
        _aggregate_log_probs("AAA", "m", [-1.0, -1.0])
