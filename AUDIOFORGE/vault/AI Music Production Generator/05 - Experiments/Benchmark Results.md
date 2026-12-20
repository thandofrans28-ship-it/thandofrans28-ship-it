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
