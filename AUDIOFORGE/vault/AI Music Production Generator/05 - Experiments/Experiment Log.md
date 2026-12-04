# Experiment Log

Every bounded improvement experiment, newest last. The machine-readable source is `benchmarks/benchmark-results.json`, and the full table is in [[Improvement Log]].
Scoring: technical gate score per brief (max 115: 100 for gates, plus up to 15 for novelty), averaged over 5 benchmark briefs; promotion needs ≥ +0.5, no pass-rate drop, and no held-out regression ([[Benchmark Results]]).

| # | Scoring | Base | Change | Bench score | Pass rate | Decision | Why |
|---|---|---|---|---|---|---|---|
| 1 | v1 | stable-1 | thunder_min_attack_s 0.08 → 0.3 | 107.907 → 107.907 | 1.0 → 1.0 | rejected | v1 metric could not see the change (file hashes did differ) |
| 2 | v1 | stable-1 | thunder_min_attack_s 0.08 → 0.6 | 107.907 → 107.907 | 1.0 → 1.0 | rejected | same blind spot → scoring v2 added a transient-margin term and a 90 s thunderstorm brief |
| 3 | v2 | stable-1 | thunder_min_attack_s 0.08 → 0.3 | 93.516 → 94.006 | 0.8 → 0.8 | rejected | +0.490, just below threshold |
| 4 | v2 | stable-1 | thunder_min_attack_s 0.08 → 0.6 | 93.516 → 94.678 | 0.8 → 0.8 | **promoted → stable-2** | +1.162; held-out 109.501 unchanged |
| 5 | v2 | stable-2 | loop_crossfade_s 4.0 → 2.0 | 94.678 → 94.685 | 0.8 → 0.8 | rejected | +0.007 |

Rollback for #4: copy `config/history/stable-1.json` to `config/stable.json`.

## Open finding
`bench-thunderstorm` (90 s) fails on every candidate under both stable-1 and stable-2: loudness lands at −26 to −34 LUFS against the −23 ±1 target, and some candidates also show abrupt rises of 10–26 dB/100 ms. The ambient profile has no limiter, so gain is capped by the −1 dBTP ceiling, and thunder peaks are far above the average level. None of the tunable settings can fix this. It needs a generator change (peak control inside the thunder layer), not a looser gate. See [[Failed Experiments]].
