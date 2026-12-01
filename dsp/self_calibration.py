"""Estimate and compensate relative gain and phase between receive channels."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


ComplexArray = NDArray[np.complexfloating]


@dataclass(frozen=True)
class CalibrationEstimate:
    """Relative channel response estimated from a shared calibration signal."""

    gain_ratio: float
    phase_offset_deg: float
    complex_ratio: complex


def estimate_channel_offset(
    reference: ComplexArray, measured: ComplexArray
) -> CalibrationEstimate:
    """Estimate the complex gain taking ``reference`` to ``measured``.

    The inputs must be aligned, non-empty complex sample arrays acquired from
    the same calibration signal. Divide ``measured`` by ``complex_ratio`` to
    compensate the estimated relative offset.
    """
    if reference.ndim != 1 or measured.ndim != 1:
        raise ValueError("Calibration inputs must be one-dimensional.")
    if reference.size == 0 or reference.shape != measured.shape:
        raise ValueError("Calibration inputs must be non-empty and equal length.")
    reference_power = float(np.vdot(reference, reference).real)
    if reference_power == 0.0:
        raise ValueError("Reference signal must have non-zero power.")

    ratio = complex(np.vdot(reference, measured) / reference_power)
    if abs(ratio) == 0.0:
        raise ValueError("Measured channel has zero estimated gain.")
    return CalibrationEstimate(
        gain_ratio=abs(ratio),
        phase_offset_deg=float(np.rad2deg(np.angle(ratio))),
        complex_ratio=ratio,
    )
