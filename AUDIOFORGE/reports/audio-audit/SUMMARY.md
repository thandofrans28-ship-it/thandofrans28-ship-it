# Audit of the four cloud-session MP3s

Date: 2026-12-04 · Tool: `python -m app.audio.audio_audit` (this session) · Files: the MP3s the cloud session sent,
256 kbps, 44.1 kHz stereo. Per-file detail: the `.md` / `.json` next to this file.
Band shares are % of mono-sum power (Welch PSD). Technical measures only; none of this says whether a track is good to listen to.

| | Distant Horizon (music) | Deep Underwater (ambient) | Sleep Brown Rain (sleep) | Brown Noise (noise) |
|---|---|---|---|---|
| Duration | 71.9 s | 120.0 s | 180.0 s | 60.0 s |
| Integrated loudness | −14.0 LUFS | −23.0 LUFS | −30.0 LUFS | −26.0 LUFS |
| True peak | −1.28 dBTP | −6.18 dBTP | −14.77 dBTP | −12.08 dBTP |
| Samples ≥ 0 dBFS / clicks | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| DC offset | ≤ 1e-6 | ≤ 1e-6 | ≤ 1e-6 | ≤ 2e-6 |
| L/R correlation | 0.735 | 0.172 | 0.216 | 0.214 |
| Mono fold-down loss | 0.62 dB | 2.32 dB | 2.16 dB | 2.17 dB |
| Spectral centroid | 445 Hz | 130 Hz | 198 Hz | 215 Hz |
| 85 % rolloff | 700 Hz | 277 Hz | 219 Hz | 214 Hz |
| Below 20 Hz | 0.001 % | **12.0 %** | 4.2 % | 4.3 % |
| 2–6 kHz | 3.0 % | 0.006 % | 1.3 % | 1.1 % |
| Above 6 kHz | 0.08 % | 0.000 % | 0.29 % | 0.46 % |
| Spectral flux (texture change) | 3.33 | 2.31 | 1.08 | 1.05 |
| Waveform repetition (max block corr.) | 0.066 | −0.033 | 0.065 | 0.005 |

Each file hits its profile's loudness target to within 0.1 LU.

## Findings

1. **No technical faults in any file:** no clipping, no clicks, no DC offset, loudness on target. No copy-paste looping either: waveform correlation between distant 2 s blocks is below 0.07 everywhere.
2. **Deep Underwater: 12 % of its power is below 20 Hz.** That's mostly inaudible and uses up headroom. Root cause: the underwater bed is brown noise through a 330 Hz lowpass with **no low cut** (`app/engines/ambient.py`, `UnderwaterLayer`). This is a defect, not a design choice. **Fixed:** the preset now has a 25 Hz low cut, which brings it to 1.6 % with loudness and peak unchanged (`reports/experiments/underwater-ab.json`).
3. **Deep Underwater: almost nothing above 2 kHz (0.006 %).** That one *is* by design: the bed is lowpassed and the bubbles are quiet. A "detailed" variant (`detail: 0.6`) raises it 20-fold to 0.18 % and lowers spectral flux from 2.33 to 1.90. Which one sounds better has to be decided by listening, so both variants are kept. The default stays dark.
4. **Distant Horizon is dull for a "cinematic" track.** 85 % of its power is below 700 Hz and only 3.1 % is above 2 kHz. The synth timbres and the mix need more presence and air. That is the next music task (gap rank 3), and it can't be fixed with a gate.
5. **The noise and sleep tracks are wide** (correlation about 0.2) and lose about 2.2 dB in mono. That's expected for decorrelated stereo noise, and harmless on phones played in mono, where they just get a little quieter. Their 4 % below 20 Hz comes from the brown-noise source; it's kept because deep brown noise is the product.
6. **Distant Horizon's stereo image is fine** (correlation 0.74, 0.6 dB mono loss).

## Reproducibility

The Windows laptop re-rendered seed 102000 and produced the same numbers as the cloud MP3 to two decimals.

## Not measured

Musical quality, enjoyment, and whether anything is monetisable: those need your ears and the platforms' rules.
