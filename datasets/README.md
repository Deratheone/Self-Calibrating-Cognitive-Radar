# Dataset plan

This directory is reserved for openly released IQ captures and their metadata. No measured capture is included yet.

## Planned capture format

- **IQ samples:** Complex I/Q, stored as interleaved little-endian `int16` (`I0, Q0, I1, Q1, ...`) in `.iq` files. Document any alternate dtype explicitly.
- **Metadata:** A UTF-8 JSON sidecar per capture (for example, `capture_0001.json`).
- **Time and units:** Record UTC capture time and use SI units for frequencies, sample rate, bandwidth, and durations.

## Planned metadata fields

| Field | Description |
|---|---|
| `capture_id` | Stable, unique capture identifier |
| `capture_time_utc` | Capture start time in ISO 8601 UTC |
| `sample_format` | IQ dtype, byte order, and interleaving |
| `sample_rate_hz` | Complex sample rate |
| `center_frequency_hz` | Tuned RF center frequency |
| `bandwidth_hz` | Configured or occupied waveform bandwidth |
| `cpi_s` | Coherent processing interval |
| `channel_names` | Receiver channel order and RF ports |
| `waveform` | FMCW or stepped-frequency configuration |
| `calibration` | Estimated per-channel gain/phase offsets and calibration time |
| `attenuation_db` | Known RF-path attenuation, when applicable |
| `labels` | Non-identifying scene, target/motion, and interference annotations |
| `synthetic` | Boolean flag; `true` for generated data and `false` for measured captures |

Do not include personal or identifying metadata. Record consent, collection conditions, and applicable RF permissions before publishing measured captures.
