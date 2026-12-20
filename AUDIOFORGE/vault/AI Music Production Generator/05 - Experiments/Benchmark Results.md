# Benchmark Results

Source: `benchmarks/benchmark-results.json` (scoring v2). Seeds are fixed, so the same settings give the same files.

## Benchmark briefs (`benchmarks/briefs/`)
| Brief | stable-1 | stable-2 (current) |
|---|---|---|
| bench-music-chill | pass · 109.18 | pass · 109.18 |
| bench-ocean-loop | pass · 110.00 | pass · 110.00 |
| bench-rain-night | pass · 109.01 | pass · 109.01 |
| bench-sleep-rain | pass · 109.98 | pass · 109.98 |
| bench-thunderstorm (90 s) | **fail** · 29.41 | **fail** · 35.22 |
| **Mean / pass rate** | 93.516 / 0.8 | 94.678 / 0.8 |

## Held-out briefs (`benchmarks/heldout/`, used only to block regressions)
| Brief | stable-1 | stable-2 trial |
|---|---|---|
| held-fireside | pass · 110.00 | pass |
| held-music-amapiano | pass · 109.72 | pass |
| held-storm-loop | pass · 108.78 | pass |
| **Mean / pass rate** | 109.501 / 1.0 | 109.501 / 1.0 |

Scores measure technical cleanliness only. They do not measure whether the audio sounds good.
See [[Experiment Log]], [[Quality Metrics]].

## 2026-12-12 acceptance and speed runs
- **Long-form speed (mission 4.3):** one study movement (seed 33, 216 s of audio) rendered in 102.0 s with the
  old per-harmonic sine loop and 62.2 s with the complex-rotation `_additive`: 1.64× faster, output identical
  (max relative difference 1.6e-12). Script `scripts/bench_movement.py`; the faster version ran first, so any
  warm-up cost counted against it.
- **Playback (4.1):** 48 of 48 starts and seeks worked in three runs, the 8 h preview included; the stall
  watchdog never fired. The 7 Dec slow starts were not reproduced. Report `reports/playback-acceptance-2026-12-12.md`.
- **Cancel (4.2):** queued, running, long-form and late cancels stopped in 0.04–1.73 s; none reached the
  library; a job after them finished. Fixed: cancelled long-form renders were listed as tracks.
  Report `reports/cancel-live-2026-12-12.md`.
