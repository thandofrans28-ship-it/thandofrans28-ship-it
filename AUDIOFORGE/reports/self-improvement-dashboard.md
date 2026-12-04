# Self-improvement dashboard

Current stable settings: **stable-2** (`config/stable.json`). Rollback: `config/history/stable-1.json`.
Scoring: v2 (gates, LUFS distance, clicks, transient margin, novelty; max 115). Technical only.

| Measure | stable-1 | stable-2 |
|---|---|---|
| Benchmark mean score (5 briefs) | 93.516 | **94.678** |
| Benchmark pass rate | 0.8 | 0.8 |
| Held-out mean score (3 briefs) | 109.501 | 109.501 |
| Held-out pass rate | 1.0 | 1.0 |

## Experiments (5 run, 1 promoted)
| Change | Result |
|---|---|
| thunder_min_attack_s 0.08→0.3 (scoring v1) | rejected, +0.000: metric blind → scoring v2 |
| thunder_min_attack_s 0.08→0.6 (scoring v1) | rejected, +0.000 |
| thunder_min_attack_s 0.08→0.3 (v2) | rejected, +0.490 (threshold 0.5) |
| thunder_min_attack_s 0.08→0.6 (v2) | **promoted**, +1.162; held-out unchanged |
| loop_crossfade_s 4→2 (stable-2) | rejected, +0.007 |

Remaining untested in policy: `loop_crossfade_s` 6, `fade_in_s` 5, `music.reverb_scale` 0.8 / 1.2.
Free OmniRoute suggestions: none (no verified free route).

## Top open problem
`bench-thunderstorm` (90 s) fails on every candidate. The ambient profile has no limiter, so thunder peaks
hit the −1 dBTP ceiling while the average stays at −26 to −34 LUFS (target −23). No tunable can fix it.
Next fix: peak control inside the thunder layer (generator change + a test), not a looser gate.

Full history: `reports/improvement-history.md` · data: `benchmarks/benchmark-results.json`.
