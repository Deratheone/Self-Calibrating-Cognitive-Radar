"""Synthetic, pre-hardware simulation of calibration, sensing, and a band hop."""

from __future__ import annotations

import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import periodogram


def estimate_complex_ratio(reference: np.ndarray, measured: np.ndarray) -> complex:
    """Estimate a relative complex channel response by least squares."""
    return complex(np.vdot(reference, measured) / np.vdot(reference, reference))


def matched_filter_snr_db(
    samples: np.ndarray, target: np.ndarray
) -> float:
    """Estimate target-to-residual power using a known synthetic target tone."""
    coefficient = np.vdot(target, samples) / np.vdot(target, target)
    fitted_target = coefficient * target
    residual_power = float(np.mean(np.abs(samples - fitted_target) ** 2))
    target_power = float(np.mean(np.abs(fitted_target) ** 2))
    return float(10.0 * np.log10(target_power / residual_power))


def spectral_interference_score_db(
    samples: np.ndarray, sample_rate_hz: float, target_frequency_hz: float
) -> float:
    """Measure the largest non-target spectral peak above the median floor."""
    frequencies, psd = periodogram(
        samples, fs=sample_rate_hz, return_onesided=False, scaling="spectrum"
    )
    target_guard = np.abs(frequencies - target_frequency_hz) > 2.0 * (
        sample_rate_hz / samples.size
    )
    non_target_psd = np.maximum(psd[target_guard].real, np.finfo(float).tiny)
    return float(
        10.0 * np.log10(np.max(non_target_psd) / np.median(non_target_psd))
    )


def main() -> None:
    """Run a deterministic dual-RX calibration and synthetic cognitive hop."""
    rng = np.random.default_rng(2027)

    # Startup calibration: a shared known signal observed with a channel offset.
    calibration_reference = (
        np.exp(1j * np.pi / 2 * rng.integers(0, 4, size=8192)).astype(np.complex128)
    )
    true_gain_ratio = 10.0 ** (1.7 / 20.0)
    true_phase_offset_deg = 12.5
    true_channel_ratio = true_gain_ratio * np.exp(
        1j * np.deg2rad(true_phase_offset_deg)
    )
    calibration_noise = 0.002 / np.sqrt(2.0) * (
        rng.standard_normal(calibration_reference.size)
        + 1j * rng.standard_normal(calibration_reference.size)
    )
    rx1_cal = calibration_reference
    rx2_cal = true_channel_ratio * calibration_reference + calibration_noise
    estimated_ratio = estimate_complex_ratio(rx1_cal, rx2_cal)
    rx2_calibrated = rx2_cal / estimated_ratio
    residual_ratio = estimate_complex_ratio(rx1_cal, rx2_calibrated)
    residual_phase_deg = float(np.rad2deg(np.angle(residual_ratio)))
    residual_gain_db = float(20.0 * np.log10(abs(residual_ratio)))

    # A moving target has a coherent Doppler tone; one candidate band is jammed.
    sample_rate_hz = 8000.0
    duration_s = 0.25
    sample_count = int(sample_rate_hz * duration_s)
    time_s = np.arange(sample_count) / sample_rate_hz
    target_frequency_hz = 120.0
    interference_frequency_hz = 920.0
    target = 0.25 * np.exp(2j * np.pi * target_frequency_hz * time_s)
    interference = 1.10 * np.exp(
        2j * np.pi * interference_frequency_hz * time_s
    )
    subband_names = ("subband_2400", "subband_2420", "subband_2440")
    channel_ratio = true_channel_ratio
    fused_by_subband: dict[str, np.ndarray] = {}

    for index, name in enumerate(subband_names):
        band_signal = target.copy()
        if index == 0:
            band_signal += interference
        noise_a = 0.18 / np.sqrt(2.0) * (
            rng.standard_normal(sample_count) + 1j * rng.standard_normal(sample_count)
        )
        noise_b = 0.18 / np.sqrt(2.0) * (
            rng.standard_normal(sample_count) + 1j * rng.standard_normal(sample_count)
        )
        rx_a = band_signal + noise_a
        rx_b = channel_ratio * band_signal + noise_b
        fused_by_subband[name] = (rx_a + rx_b / estimated_ratio) / 2.0

    scores = {
        name: spectral_interference_score_db(
            samples, sample_rate_hz, target_frequency_hz
        )
        for name, samples in fused_by_subband.items()
    }
    initial_subband = subband_names[0]
    selected_subband = min(scores, key=scores.__getitem__)
    snr_before_db = matched_filter_snr_db(
        fused_by_subband[initial_subband], target
    )
    snr_after_db = matched_filter_snr_db(
        fused_by_subband[selected_subband], target
    )
    snr_recovery_db = snr_after_db - snr_before_db

    print("SYNTHETIC PRE-HARDWARE VERIFICATION - no USRP measurements")
    print(
        f"Calibration: estimated offset {20.0 * np.log10(abs(estimated_ratio)):.3f} dB, "
        f"{np.rad2deg(np.angle(estimated_ratio)):.3f} deg"
    )
    print(
        f"Calibration residual: {residual_gain_db:.4f} dB, "
        f"{residual_phase_deg:.4f} deg"
    )
    print("Sub-band interference scores (peak-to-median):")
    for name, score in scores.items():
        print(f"  {name}: {score:.2f} dB")
    print(f"Cognitive hop: {initial_subband} -> {selected_subband}")
    print(f"Matched-filter SNR before hop: {snr_before_db:.2f} dB")
    print(f"Matched-filter SNR after hop:  {snr_after_db:.2f} dB")
    print(f"Synthetic SNR recovery:       {snr_recovery_db:.2f} dB")

    figure, (spectrum_axis, score_axis) = plt.subplots(1, 2, figsize=(12, 4.5))
    for name in (initial_subband, selected_subband):
        frequencies, psd = periodogram(
            fused_by_subband[name],
            fs=sample_rate_hz,
            return_onesided=False,
            scaling="spectrum",
        )
        shifted_frequencies = np.fft.fftshift(frequencies)
        shifted_psd = np.fft.fftshift(psd.real)
        spectrum_axis.plot(
            shifted_frequencies,
            10.0 * np.log10(np.maximum(shifted_psd, np.finfo(float).tiny)),
            label=name,
        )
    spectrum_axis.set(
        title="Synthetic dual-RX Doppler spectra",
        xlabel="Baseband frequency (Hz)",
        ylabel="Power (dB, arbitrary)",
    )
    spectrum_axis.legend()
    score_axis.bar(list(scores), list(scores.values()), color=["tab:red", "tab:blue", "tab:blue"])
    score_axis.set(
        title="Synthetic sub-band interference scores",
        ylabel="Peak-to-median score (dB)",
    )
    score_axis.tick_params(axis="x", labelrotation=25)
    figure.suptitle("SYNTHETIC PRE-HARDWARE VERIFICATION — not measured data")
    figure.tight_layout()
    if figure.canvas.__class__.__module__ == "matplotlib.backends.backend_agg":
        print("Matplotlib is using a non-interactive backend; plot display skipped.")
    else:
        plt.show()


if __name__ == "__main__":
    main()
