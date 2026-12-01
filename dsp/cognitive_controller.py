"""Starter decision logic for cognitive sub-band and CPI adaptation."""

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class CognitiveDecision:
    """Sub-band selection and recalibration recommendation."""

    selected_subband: str
    recalibrate: bool
    cpi_s: float


def select_subband(
    interference_score_db: Mapping[str, float],
    current_subband: str,
    *,
    cpi_s: float,
) -> CognitiveDecision:
    """Choose the sub-band with the lowest interference score.

    Scores should be comparable peak-to-median spectral indicators. CPI policy
    and thresholds should be tuned with recorded data before hardware use.
    """
    if not interference_score_db:
        raise ValueError("At least one sub-band score is required.")
    if cpi_s <= 0.0:
        raise ValueError("CPI must be positive.")

    selected = min(interference_score_db, key=interference_score_db.__getitem__)
    return CognitiveDecision(
        selected_subband=selected,
        recalibrate=selected != current_subband,
        cpi_s=cpi_s,
    )
