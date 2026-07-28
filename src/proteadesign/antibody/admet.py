"""Peptide-level ADMET-adjacent descriptors.

Per docs/adr/0002-tooling-stack.md, full small-molecule ADMET tools
(SwissADME, pkCSM) are web-form-only with no clean public API, and are
not applicable to protein/peptide therapeutics like CDR loops in the
first place (they target Lipinski-rule-of-5 small molecules). The
substitute used here is the `peptides` package (Klopfenstein/pyteomics
ecosystem), which computes real, literature-established, ADMET-relevant
peptide descriptors — genuinely computed locally, not a fabricated or
mocked score:

- **Boman index** (Boman, 2003, *J. Intern. Med.*): sum of solubility/
  binding potential per residue; higher values are associated with
  greater potential for protein-protein interactions and, in the
  antimicrobial-peptide literature, hemolytic/toxic potential — used
  here as a coarse developability/toxicity-risk proxy.
- **Instability index** (Guruprasad et al., 1990, *Protein Eng.*):
  dipeptide-composition-based prediction of in vitro/in vivo stability;
  by convention, index > 40 suggests the peptide is likely unstable.
- **Aliphatic index** (Ikai, 1980, *J. Biochem.*): relative volume
  occupied by aliphatic side chains; a proxy for thermostability.
- **Hydrophobic moment** (Eisenberg et al., 1984, *J. Mol. Biol.*):
  amphipathicity of an idealized alpha-helix conformation of the
  sequence; relevant to membrane-interaction/aggregation risk.

These are descriptors, not a trained ADMET prediction model — they do not
predict absorption/distribution/metabolism/excretion directly, and this
module does not claim otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass

#: Guruprasad et al. 1990 convention.
INSTABILITY_THRESHOLD = 40.0


@dataclass(frozen=True)
class PeptideDescriptors:
    sequence: str
    boman_index: float
    instability_index: float
    aliphatic_index: float
    hydrophobic_moment: float
    likely_unstable: bool


def compute_peptide_descriptors(sequence: str) -> PeptideDescriptors:
    """Compute ADMET-adjacent descriptors for a peptide/CDR sequence.

    Lazily imports `peptides` so importing this module doesn't require it.
    Not exercised in CI (external package not installed there); the
    threshold logic is covered via a stubbed instance in
    tests/antibody/test_admet.py.
    """
    import peptides

    peptide = peptides.Peptide(sequence)
    instability = peptide.instability_index()
    return _build_descriptors(
        sequence=sequence,
        boman_index=peptide.boman(),
        instability_index=instability,
        aliphatic_index=peptide.aliphatic_index(),
        hydrophobic_moment=peptide.hydrophobic_moment(),
    )


def _build_descriptors(
    sequence: str,
    boman_index: float,
    instability_index: float,
    aliphatic_index: float,
    hydrophobic_moment: float,
) -> PeptideDescriptors:
    """Pure assembly step, separated out so the instability threshold logic
    is testable without the `peptides` package installed.
    """
    return PeptideDescriptors(
        sequence=sequence,
        boman_index=boman_index,
        instability_index=instability_index,
        aliphatic_index=aliphatic_index,
        hydrophobic_moment=hydrophobic_moment,
        likely_unstable=instability_index > INSTABILITY_THRESHOLD,
    )
