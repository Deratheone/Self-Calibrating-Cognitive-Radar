# Self-Calibrating Cognitive Radar

[![IEEE RadarConf'27](https://img.shields.io/badge/IEEE-RadarConf%2727-blue)](https://www.radarconf.org/)
[![Theme 5.4](https://img.shields.io/badge/Theme-5.4-informational)](#project-overview)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![GNU Radio](https://img.shields.io/badge/GNU%20Radio-gr--uhd-orange.svg)](https://www.gnuradio.org/)

## Project overview

**Theme:** 5.4 — Cognitive Radar and Radar–Communications Spectrum Coexistence

This project explores a self-calibrating, dual-receiver cognitive radar on a USRP B210. A coupled pipeline calibrates inter-channel gain and phase and measures direct-path/clutter leakage, senses sub-band interference and motion signatures, then adapts the operating sub-band, waveform bandwidth, and coherent processing interval (CPI). The design targets low-power FMCW or stepped-frequency operation in the 2.40–2.4835 GHz S-band ISM allocation, with a possible 5.725–5.875 GHz configuration.

![System Block Diagram](docs/fig1_block_diagram.png)

The diagram above is the project system block diagram. Simulation output is synthetic pre-hardware verification only. No USRP measurements are represented in this repository.

## Hardware and software

| Area | Planned configuration |
|---|---|
| SDR | 1 × NI USRP B210 with shared LO |
| RF connections | TX on RF A TX/RX; dual RX on RF A RX2 and RF B TX/RX; terminate RF B RX2 with 50 Ω |
| Antennas and RF accessories | 3 × VERT2450 monopoles (2.4 / 5 GHz), SMA cables, fixed 10–30 dB SMA attenuators |
| Waveform | Low-power FMCW or stepped-frequency; 5–20 MHz bandwidth |
| Processing | 50–250 ms coherent processing interval |
| Radio software | GNU Radio with gr-uhd |
| DSP and visualization | Python, NumPy, SciPy, PyQtGraph; Matplotlib for simulation plots |

Use suitable attenuation and follow local RF regulations and lab safety procedures when connecting or transmitting with hardware.

## Processing pipeline

1. **Self-calibration:** Estimate inter-channel gain and phase offset and establish a direct-path/clutter leakage baseline on startup and after retunes.
2. **Motion and spectrum sensing:** Detect sub-band interference and derive dual-channel Doppler/motion signatures.
3. **Cognitive shaping and control:** Select a sub-band and waveform configuration, adapt CPI, and trigger recalibration when needed.

## Performance targets

These are design targets, not measured results.

| Metric | Target |
|---|---:|
| Residual inter-channel phase error | ≤ 2° |
| Inter-channel gain imbalance | ≤ 0.5 dB |
| SNR gain from adaptation | ≥ 6 dB |
| Adaptation latency | < 0.5 s |

## Repository layout

| Path | Contents |
|---|---|
| `docs/` | Block diagram and technical documentation |
| `gnuradio/` | Planned B210 GNU Radio flowgraphs |
| `dsp/` | Python package for calibration, sensing, and control |
| `sim/` | Synthetic, pre-hardware cognitive-loop simulation |
| `datasets/` | Planned open IQ capture format and metadata |

## Quick start

Use Python 3.10 or newer. Install the simulation dependencies and run the standalone synthetic simulation:

```powershell
python -m pip install -r requirements.txt
python sim/sim_cognitive_loop.py
```

The script prints calibration and sub-band selection diagnostics, plots synthetic pre/post-hop spectra, and reports the simulated SNR recovery. It does not require GNU Radio or USRP hardware.
