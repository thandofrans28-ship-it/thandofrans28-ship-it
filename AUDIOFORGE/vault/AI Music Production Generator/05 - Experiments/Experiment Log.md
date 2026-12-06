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

## Session 4 (2026-12-05, evening): verification of actual rendered files

**E1: render verification.** `scripts/verify_renders.py` read every demo master and MP3. The first long-form study file had silent stretches of 22.8 s (start) and 44.1 s (852 s) and 4.5 % silence overall, while its `background` gate passed. Root cause, by stem isolation: the v2 pad stem measured -23 dB, the mix -86 to -130 dB when only the pad played; a single v2 pad note was -33.7 dB but -103 dB after the 25 Hz high-pass. `voice_v2` took `np.cumsum` of a scalar, so the saw bank got a one-sample phase and broadcast a DC constant. Fixed; regression tests added. The first collection is invalid (`releases/_superseded-padbug-2026-12-05/`). The pad-bug 8 h sleep file was correctly BLOCKED by the sleep gate (7 % silence, 121 dB/100 ms rise).

**E2: timbre v1 vs v2 after the fix** (`reports/experiments/timbre-v1-v2.md`; 6 styles x 3 seeds, 30 s, loudness-matched). v2 has more energy above 2 kHz on every style but by only 0.4-1.6 points; it is wider (lower mid/side), mono loss under 1 dB. Focus is dark in both (centroid ~306 Hz). Loudness-matched WAV pairs for blind listening: `benchmarks/runs/timbre-ab/`. No promotion: listening decides.

**E3: game loop join.** All 6 candidates failed the unchanged 3 dB join gate at 8-10 dB (wrap onto a kick downbeat). Fix: rotate the loop to the steadiest point of bar 1 (`synth._steady_cut`). Re-rendered demo: step 0.0 dB, jump ratio 0.011, offset 0.334 s, release-ready.

**E4: long-form continuity A/B** (`reports/experiments/longform-continuity-ab-study.json`; study 15 min, seeds 601 and 602).

| Seed | Continuity | Join level steps (dB) | LRA (LU) | Tempos | Join abruptness (median percentile) |
|---|---|---|---|---|---|
| 601 | off | 1.95, 1.94, 3.4, 2.89, 1.86 | 3.66 | 84, 73, 65, 76, 77, 74 | 94.0 |
| 601 | on | 0.96, 1.03, 0.66, 1.28 | 2.77 | 82, 81, 79, 78, 79 | 89.2 |
| 602 | off | 3.16, 1.3, 0.97, 1.54 | 3.23 | 78, 87, 64, 83, 61 | 94.7 |
| 602 | on | 0.58, 1.25, 0.98, 0.84, 0.89 | 2.49 | 76, 78, 75, 76, 76, 76 | 93.6 |

Decision: continuity on by default (better on every measure, no regression). Not solved: joins remain among the most abrupt seconds of each file. Full-length demos agree (study 95th, work 96th, dining 96th percentile).

**E5: speed.** After the pad fix, v2 pads cost ~70 `np.sin` evaluations per sample per note; the 8 h sleep render fell to ~1.6x realtime. A per-note wavetable is exact to -92 dB and 7-11x faster on the saw bank (test pinned at -80 dB). QA: the click detector's O(n*w) convolution replaced by an exact cumulative-sum mean; a true-peak skip bound was tried and reverted (bound 2.24x, too loose to help music).
## Session 5 (2026-12-06): transitions

**Correction to E4 and the demo numbers.** The "join abruptness percentile" was biased: it ranked the max within ±20 s of a join against single seconds, and the max of 41 draws sits near the 98th percentile with no join at all. Fixed in `scripts/verify_renders.py` (join windows vs windows ≥ 60 s from any join), pinned by `tests/test_transition_metric.py`. Fair numbers for the demos at 3 s: study 22, work 17, dining 17, sleep 60. E4's continuity decision still stands (smaller level steps, lower LRA); its percentile column does not.

**E6: what changes at a join** (`scripts/transition_probe.py`, `reports/experiments/transition-probe-w3.json` and `-w15.json`). At 15 s, level and spectrum change less at joins than elsewhere. Harmony (12-bin chroma) is the outlier: work 98, dining 86, study 73 percentile, even when style, key and scale stay the same. Cause: every movement writes a new chord progression. Sleep: level/low/width 68-76 percentile but under 1 dB, so it needs listening.

**E7: harmony carry A/B** (`scripts/transition_ab.py`, `reports/experiments/transition-ab-work.json`; work, 20 min, v1, seeds 11/22/33, 18 joins). Chroma change at joins ÷ elsewhere, median of seeds:

| Variant | Chroma ratio | Chroma pct (15 s) | Gates | LRA (LU) |
|---|---|---|---|---|
| base (fresh) | 1.91 | 98.1 | pass | 1.95-2.12 |
| carry | 1.65 | 95.8 | pass | 1.94-2.59 |
| carry70 | 1.14 | 82.1 | pass | 1.98-2.59 |
| carryhold | **0.99** | **50.2** | pass | 1.89-2.6 |

carry fixes same-key joins (percentile 100 → 20-74); joins with a key change stay at 100 until the key is held as well (carryhold). carry70 only looks better through luck in which joins it skipped. Cost of carryhold: one key and one progression for the whole piece. Not promoted; needs listening. Next outlier: stereo width (~96 percentile in every variant): each movement has a constant width, 1-4 dB apart (side/mid), with side 14-19 dB below mid.

## Session 6 (2026-12-06): harmonic continuity vs musical variety

All renders below are 20 min with timbre v1. Every one passed its profile gate. The join score is the median percentile among windows ≥ 60 s from any join, at the 15 s scale (50 = no more abrupt than elsewhere). Data:
- `reports/experiments/transition-ab-{work,sleep,study}.json`
- `variety-work.jsonl`, `variety-sleep-study.jsonl`
- `width-work.jsonl`

The full tables are in [[System Status]] section 4.

**E8: harmony strategies C–F on carryhold** (work, seeds 11/22/33). Each strategy is a separate option. None changes the section that meets a join.

| Strategy | Join combined / chroma | Distinct chords | Harmony repeat share |
|---|---|---|---|
| carryhold (A) | 1.0 / 50.2 | 8 | 0.94 |
| C hold_voicing | 1.2 / 54.6 | 8 | 0.89 |
| D hold_develop | **16.0** / 55.3 | 8 | 0.78 |
| E hold_modulate | 1.0 / 32.7 | 13 | 0.81 |
| F hold_bsection | 1.8 / 20.2 | 12 | **0.67** |
| base | 9.4 / 98.1 | 14 | 0.25 |

- **F** keeps carryhold's joins and restores near-base chord variety. It is the best balance measured, pending listening.
- **D** gives the most texture and dynamics variety, but the join score gets worse. Cause: a layer dropped for a whole movement makes the texture jump at the crossfade.
- **C** changes voicings, which the pitch-class metrics cannot see. Only listening can judge it.

**E9: modes evaluated separately.** These rows use the 2-seed A/B renders, not the demo files.

- **Sleep:** combined ≈ 50 for every variant, so sleep joins were never more abrupt than the rest. Carryhold halves join chroma (25 vs 40), and harmony repeats rise only to 0.46.
- **Study:** carry and carryhold cut the combined join score from 67 to 28. Carryhold also keeps more new melody late in the track (21 vs 14 four-grams/min).
- **Dining:** base joins rank at the 98th percentile for chroma; see E12.
- **Correction (later the same day):** sleep should keep `fresh`. Carryhold's lower chroma brings no gain on joins that are already unremarkable, and it cuts chords from 12.5 to 7.

**E10: stereo width glide** (work, 3 seeds).

| | Max join width step | Median join width step | Median width | Mono loss |
|---|---|---|---|---|
| without glide | 5.0–10.5 dB | 1.7–2.9 dB | as before | −0.1 to −0.2 dB |
| with glide | 2.0–4.8 dB | 0.4–1.4 dB | ≤ 0.9 dB narrower | unchanged |

The glide removes the outliers without narrowing the mix. It is a candidate default, pending listening.

**E11: free-model check.** The Gemini 3.5 Flash-Lite route reviewed `scripts/vault_check.py` in 20 s at cost 0. It found 1 valid bug (`[[Note.md]]`), which was fixed. That reply also exposed a `free_agent` bug: `--file` dropped the question. Fixed, with a test.

**E12: final batch and consolidated result.** The batch rendered D2 `hold_develop_inner` and F + width glide on work (3 seeds), and F and F + width on dining and study (2 seeds). All 12 renders pass their gates; 60/60 across the whole experiment.

| Mode | Variant | Join combined / chroma | Distinct chords | Harmony repeat share |
|---|---|---|---|---|
| work | D2 hold_develop_inner | 12.4 / 54.2 | 8 | 0.78 |
| work | F + width | 1.8 / 20.2 | 12 | 0.67 |
| dining | base | 0.2 / 98.1 | 14.5 | 0.15 |
| dining | F (+ width) | 1.25 / 7.45 | 11.5 | 0.58 |
| study | base | 66.7 / 76.8 | 14 | 0.19 |
| study | F | 28.5 / 37.9 | 13 | 0.36 |

- **D2 did not fix D.** Thinning creates its own audible texture change. Both are dropped.
- **Width glide** changes no notes; it halves the width step at joins (dining join-width percentile 96 to 54) and narrows the median width by at most 0.8 dB.
- **Candidates:** F + width glide for work, dining and study; `fresh` for sleep. These are pending Thando's blind listening test.

Full report: `reports/experiments/consolidated-report-2026-12-06.md`. Blind pack: `benchmarks/runs/listening-pack-2026-12-06/` (28 clips; `sheet.md`; open `key.json` only after scoring). Tables are regenerated by `scripts/experiment_report.py`.
