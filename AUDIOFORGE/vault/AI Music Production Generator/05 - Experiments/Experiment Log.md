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

## Manual generator experiments (laptop, 2026-12-04)

**U1: underwater low cut and detail** (`benchmarks/experiments/underwater-ab.json`, results in `reports/experiments/underwater-ab.json`).
- Problem: the cloud demo's `deep-underwater-soundscape-102000` puts 12.0 % of its power below 20 Hz. Root cause: the `UnderwaterLayer` bed is brown noise with a lowpass and no low cut.
- Hypothesis: a 25 Hz 2nd-order high-pass on the bed removes most of that energy without changing loudness, peak or gates.
- Result (seed 102000): sub-20 Hz 12.04 % → **1.58 %**; LUFS −23.0 → −23.0; true peak −6.18 → −5.74 dBTP; clicks 0 → 0; all gates pass. **Promoted** into the `deep_underwater` preset. The engine default is unchanged.
- Variant B (`detail: 0.6`), seed 102001 compared with stable at the same seed: power above 2 kHz 0.009 % → 0.180 %; sub-20 Hz 15.07 % → 2.05 %; spectral flux 2.33 → 1.90; passes. **Not promoted**: choosing between A and B is a listening decision for Thando.
- Side finding: the pipeline's novelty term looks at earlier releases, so re-running a brief after its own release picks a different candidate (102001 instead of 102000). Output reproduces exactly only when the release history is the same.

**T1: thunder peak cap** (laptop). Measured: thunder strikes peak at 2.8–8.1 against a rain-and-wind bed that peaks at 0.70 (RMS 0.066), which is 32–42 dB higher. Added an opt-in `peak_cap` per strike (pure gain, applied after the reverb) and the tunable `ambient.thunder_peak_cap` [1.0, 2.0]. Measured through the bounded `improve` loop (1 cycle): benchmark score 94.678 → **107.934**, pass rate 0.8 → **1.0** (bench-thunderstorm now passes), held-out 109.501 → 109.501. **Promoted → stable-3.** Rollback: copy `config/history/stable-2.json` to `config/stable.json`. The open finding below is resolved.

**M1: music air shelf** (`benchmarks/experiments/music-air.json`, results in `reports/experiments/music-air.json`, 2026-12-05). Problem: the cinematic demo has 85 % of its power below 700 Hz. Change: `music.air_db`, a 4 kHz high shelf on the mix. Clean pair at seed 101001: power above 2 kHz 3.75 % → 5.91 %, centroid 432 → 524 Hz, LUFS −14.0 and TP −1.3 unchanged, gates pass. (+3 dB selected seed 101002, so it isn't comparable.) **Not promoted**: the lift is modest and timbre is a listening call. Root causes left in the arrangement: the `lead` voice is lowpassed at 4f+800 Hz and the reverb is damped at 4.5 kHz. Listen: `releases/exp-music-air0` vs `releases/exp-music-air6`.

**M2: open arrangement** (`benchmarks/experiments/music-open.json`, 2026-12-05). The root cause was named independently by the main session and the Gemini free agent: the lead is lowpassed at 4f+800 Hz and the reverb damped at 4.5 kHz. `music.open_arrangement` opens these to 8f+3000 Hz and 8.5 kHz. Clean pair at seed 101002 (both at air +3): power above 2 kHz 3.72 → 4.20 %, centroid 471 → 489 Hz, L/R correlation 0.735 → 0.833 (narrower), mono loss 0.62 → 0.38 dB; LUFS, true peak, clicks and gates unchanged. **Not promoted**: the change is small, it narrows the stereo image, and better sound needs ears. Strongest measured brightening so far is still air +6 dB (5.91 %). Listen: `releases/exp-music-open`, `exp-music-open-air3`, `exp-music-air6`.

**Improve batch 2026-12-05** (`improve --cycles 3`; one process, cycles run one after another, so no concurrent promotion is possible). Base stable-3, scoring v2, same benchmark and held-out briefs. Each cycle changes one tunable, renders the 5 benchmark briefs and compares against the cached stable-3 baseline:

| Cycle | Hypothesis | Change | Score gain | Decision |
|---|---|---|---|---|
| 1 | A looser thunder cap keeps more drama without failing gates | `thunder_peak_cap` 1.0 → 2.0 | +0.110 | rejected (< 0.5) |
| 2 | A longer loop crossfade smooths the join | `loop_crossfade_s` 4 → 6 | +0.001 | rejected |
| 3 | A slower fade-in reduces the opening rise | `fade_in_s` 3 → 5 | +0.058 | rejected |

Files changed by the loop: `benchmarks/benchmark-results.json`, `reports/improvement-history.md`, the [[Improvement Log]]. `config/stable.json` was untouched: no promotion. Total 1451 s. Every tunable in the policy has now been tried; the next gains need new generator code, not parameter tweaks.

Method note: candidate selection includes novelty against earlier releases, so re-running a brief can pick a different seed. Compare variants only where the selected seed matches.

## Open finding
`bench-thunderstorm` (90 s) fails on every candidate under both stable-1 and stable-2: loudness lands at −26 to −34 LUFS against the −23 ±1 target, and some candidates also show abrupt rises of 10–26 dB/100 ms. The ambient profile has no limiter, so gain is capped by the −1 dBTP ceiling, and thunder peaks are far above the average level. None of the tunable settings can fix this. It needs a generator change (peak control inside the thunder layer), not a looser gate. See [[Failed Experiments]].
