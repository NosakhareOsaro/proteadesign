"""ESM-2 pseudo-perplexity scoring — actually runs locally on CPU.

Per docs/adr/0002-tooling-stack.md, ESM-2 is the one Phase 2 generative
component genuinely CPU-feasible in this environment: this module uses the
smallest public ESM-2 checkpoint, `esm2_t6_8M_UR50D` (8M parameters), which
scores a ~50-residue sequence in well under a second on CPU. Unlike
RFdiffusion/ProteinMPNN/ColabFold, this is real, executed inference — not
a documented-but-unrun CLI contract.

Metric: masked-marginal pseudo-perplexity — for each position i, mask
residue i, take the model's log-probability of the true residue at i given
all other (unmasked) positions, sum over all positions, and exponentiate
the negative mean. This is the standard sequence-plausibility metric used
in the protein language model literature for filtering/scoring generated
sequences (see the ESM-2 paper, Lin et al. 2023 *Science*, and its use in
downstream design pipelines). It is a proxy for "does this sequence look
like a plausible protein to a language model trained on natural
sequences" — distinct from pLDDT/ipTM, which come from a structure
prediction model (ColabFold, in this project — see colabfold.py) and are
not computed by this module.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

DEFAULT_MODEL_NAME = "esm2_t6_8M_UR50D"


@dataclass(frozen=True)
class ESM2ScoreResult:
    sequence: str
    model_name: str
    pseudo_perplexity: float
    mean_log_prob: float


def compute_pseudo_perplexity(
    sequence: str, model_name: str = DEFAULT_MODEL_NAME
) -> ESM2ScoreResult:
    """Compute masked-marginal pseudo-perplexity for a sequence using ESM-2.

    Lazily imports torch/esm so that importing this module (and any CLI
    built on it) does not require the `generative` extra to be installed.
    Not exercised in CI (model download required); see
    tests/generative/test_esm_scoring.py for what IS covered there (pure
    aggregation math via a stubbed per-position log-prob list).
    """
    import esm
    import torch

    model, alphabet = getattr(esm.pretrained, model_name)()
    model.eval()
    batch_converter = alphabet.get_batch_converter()

    _, _, tokens = batch_converter([("query", sequence)])
    log_probs_per_position: list[float] = []

    with torch.no_grad():
        for i in range(len(sequence)):
            masked_tokens = tokens.clone()
            seq_pos = i + 1  # offset by 1 for the BOS token
            true_token = masked_tokens[0, seq_pos].item()
            masked_tokens[0, seq_pos] = alphabet.mask_idx

            logits = model(masked_tokens)["logits"]
            log_probs = torch.log_softmax(logits[0, seq_pos], dim=-1)
            log_probs_per_position.append(log_probs[true_token].item())

    return _aggregate_log_probs(sequence, model_name, log_probs_per_position)


def _aggregate_log_probs(
    sequence: str, model_name: str, log_probs_per_position: list[float]
) -> ESM2ScoreResult:
    """Pure aggregation step, separated out so it is testable without
    loading any model — this is what tests/generative/test_esm_scoring.py
    actually exercises in CI.
    """
    if len(log_probs_per_position) != len(sequence):
        raise ValueError(
            f"Expected one log-prob per residue ({len(sequence)}), got {len(log_probs_per_position)}"
        )
    mean_log_prob = sum(log_probs_per_position) / len(log_probs_per_position)
    pseudo_perplexity = math.exp(-mean_log_prob)
    return ESM2ScoreResult(
        sequence=sequence,
        model_name=model_name,
        pseudo_perplexity=pseudo_perplexity,
        mean_log_prob=mean_log_prob,
    )
