"""Starter utilities for sub-band interference and motion sensing."""

from dataclasses import dataclass
from typing import Mapping

import numpy as np
from numpy.typing import NDArray
from scipy.signal import periodogram


ComplexArray = NDArray[np.complexfloating]


@dataclass(frozen=True)
class SubbandAssessment:
    """Power and peak-to-median spectral score for one sub-band."""

    mean_power: float
    spectral_peak_to_median_db: float


def assess_subband(
    samples: ComplexArray, sample_rate_hz: float
) -> SubbandAssessment:
    """Summarize sub-band power and relative spectral peaks.

    The peak-to-median score is a simple interference indicator; it is not a
    substitute for a calibrated detector or a field measurement.
    """
    if samples.ndim != 1 or samples.size < 2:
        raise ValueError("Samples must be a one-dimensional array of length >= 2.")
    if sample_rate_hz <= 0.0:
        raise ValueError("Sample rate must be positive.")

    _, psd = periodogram(
        samples, fs=sample_rate_hz, return_onesided=False, scaling="spectrum"
    )
    positive_psd = np.maximum(psd.real, np.finfo(float).tiny)
    score_db = float(
        10.0 * np.log10(np.max(positive_psd) / np.median(positive_psd))
    )
    return SubbandAssessment(
        mean_power=float(np.mean(np.abs(samples) ** 2)),
        spectral_peak_to_median_db=score_db,
    )


def rank_subbands(
    samples_by_subband: Mapping[str, ComplexArray], sample_rate_hz: float
) -> dict[str, SubbandAssessment]:
    """Assess each named sub-band independently."""
    if not samples_by_subband:
        raise ValueError("At least one sub-band is required.")
    return {
        name: assess_subband(samples, sample_rate_hz)
        for name, samples in samples_by_subband.items()
    }
