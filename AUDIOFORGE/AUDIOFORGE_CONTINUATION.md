# AUDIOFORGE continuation

Read this first in every new session, then run the "Resume checklist". Keep it current at the end of each
session. Facts here were true when written; verify before building on them.

## Latest: 2026-12-12

Read `OWNER_REPORT_2026-12-12.md` and section 00 of `AUDIOFORGE_SYSTEM_STATUS.md` first; they supersede the older
sections below where they disagree. Rules from `HANDOFF_2026-12-12.md` section 6 still apply (R0 spend, no merge of
PR #6/#7, no deletion, voice data local only, one heavy render at a time, privacy check before each commit, no
`Co-Authored-By`). Next build: reproducible projects (`reports/future-features-ranking-2026-12-12.md`). Waiting on
Thando: listening (B1/B2), backup location (B3), voice licence (B4), distributor (B5).

## Where things stand (2026-12-05, session 4 on the laptop)

- Branch `claude/audioforge-local-recovery`, draft PR #7 stacked on draft PR #6 (#6 untouched at `0e4ee76`).
  CI green on `f12c7fe`; re-check on the newest head.
- Stable settings `stable-3` (v1 timbre). Rollback copies in `config/history/`. Long-form now also defaults to v1.
- Tests: 185 pass locally, 0 fail (2026-12-06).
- Session 4 found and fixed, by checking the actual rendered files:
  - v2 pad was a DC constant (silent after the high-pass): 22.8 s and 44.1 s silent stretches in the study demo.
    The first demo collection is invalid and kept only for the record in `releases/_superseded-padbug-2026-12-05/`.
  - Game loop failed its 3 dB join gate (8-10 dB): loops now start at the steadiest point of bar 1.
  - Long-form continuity rules (style kept p=0.7, tempo drift <=3 BPM, intro/outro only at the ends):
    join level steps ~2.3 -> ~1.0 dB (the "~90th percentile" quoted then was the biased metric, see below).
  - Optional ambient bed (`--bed`, sleep/noise presets only); fades clamped to 25 % of short pieces.
  - QA click detector: O(n*w) convolution replaced by an exact cumulative-sum mean (equality test pinned).
- Demo collection complete (2026-12-06 04:45, log ends "collection: done"). All nine in `releases/demo-*`,
  all AWAITING_HUMAN_APPROVAL, gates PASS, each long-form verified from the file (`scripts/verify_renders.py`).
  8 h sleep (v2, continuity, bed `sleep_brown_rain`): 28800.0 s exact, PCM_24, -29.33 LUFS, TP -15.86 dBTP,
  silence only in the 5.7 s fade-in and 20.5 s fade-out, MP3 matches, max join step 1.19 dB. Render 4 h
  35 min (1.78x realtime) + QA 40 min + verify 30 min, peak RAM 1.32 GB. 8 h is feasible, overnight only.
- **Correction (session 5, 2026-12-06): "joins rank ~90-97th percentile" was a metric artefact.** The old
  score took the max within +-20 s of a join and ranked it against single seconds; the max of 41 draws sits
  near the 98th percentile even with no join. `verify_renders.detectability` now ranks join windows against
  windows >= 60 s from any join (pinned by `tests/test_transition_metric.py`). Fair numbers for the demos
  (3 s scale): study 22, work 17, dining 17, sleep 60. Loudness and spectrum change *less* at joins than
  elsewhere. Sleep at 15 s ranks 68-76 on level/low/width, but the steps are < 1 dB against a very static
  baseline: a listening question, not a measured defect.

## Session 5: transition investigation (2026-12-06)

Tool: `scripts/transition_probe.py` (per-second level, centroid, low/mid/high bands, stereo width, 12-bin
chroma; fair null at 3 s and 15 s) and `scripts/transition_ab.py MODE MIN VARIANTS SEEDS` (v1 renders into
`benchmarks/runs/transition-ab`, results in `reports/experiments/transition-ab-MODE.json`).

- At 15 s, **harmony (chroma) is the outlier** at joins: work 98, dining 86, study 73 percentile, boundary
  change 1.2-1.9x the rest of the file, even at joins with the same style, key and scale. Cause: every
  movement writes a new chord progression.
- New option `produce_longform(harmony=...)` (default `"fresh"` = old output, bit-identical RNG streams):
  `carry` reuses the previous movement's progression; `carry70` with p=0.7; `carryhold` also keeps the key.
- Work, 20 min, seeds 11/22/33, 18 joins, all gates pass, LRA unchanged (1.9-2.6 LU). Chroma change at
  joins / elsewhere (median of seeds): base 1.91x, carry 1.65x, carry70 1.14x (luck: it skipped some
  key-change joins), **carryhold 0.99x** (joins indistinguishable in harmony, percentile 50).
  carry fixes same-key joins (percentile 100 -> 20-74); key-change joins stay at 100 until the key is held.
- Cost of carryhold: one key and one progression for the whole piece. Variety must be judged by ear.
- After harmony, **stereo width** is the remaining outlier (~96th percentile in every variant): width is
  constant inside a movement and differs 1-4 dB (side/mid) between movements; side sits 14-19 dB below mid.
- Not done: dining/study A/B, sleep key-change frequency, width matching, QA speed.
- No background jobs running for AUDIOFORGE at the end of session 5.

## Session 6: continuity vs variety, width glide, operational audit (2026-12-06)

Operational state, jobs, audio inventory, results tables and known issues now live in
`AUDIOFORGE_SYSTEM_STATUS.md`, the authoritative report; read it first. Vault: start at
`00 - Command Centre/AudioForge Index`. Sync and verify with `scripts/vault_check.py --sync`.

- Code in `d5936e0`:
  - `scripts/variety_probe.py`;
  - harmony options hold_voicing, hold_develop, hold_modulate and hold_bsection;
  - `produce_longform(width_glide=True)`;
  - QA speed (float32 true peak; 30-min analyse 104 s → 73 s under load, numbers identical).
- Results so far:
  - **F (hold_bsection)** keeps carryhold's join continuity and brings back near-base chord variety (work).
  - **D (hold_develop)** worsens joins (a whole-movement layer drop), so it needs thinning only inside movements.
  - **Width glide** cuts the max join width step from 5–10.5 dB to 2–4.8 dB without narrowing the mix.
  - Study: carry/carryhold join score 67 → 28. Sleep joins were never abrupt (≈ 50).
- This session, after the audit:
  - `scripts/vault_check.py` (check plus safe `--sync`, tests);
  - `scripts/width_probe.py`;
  - `free_agent` now keeps the question when `--file` is given;
  - three Haiku research reports, reviewed and spot-checked, are in vault `01 - Research/*2026-12-06`.
- Later in session 6:
  - job registry (`app/core/jobs.py`, `app.cli jobs`, dashboard `/api/system`);
  - memory-headroom guard (>= 3 GB);
  - `hold_develop_inner` (D2);
  - `scripts/experiment_report.py`;
  - `scripts/listening_pack.py`.
- Every experiment finished: 60/60 renders pass their gates. The final batch was D2 and F+width on work,
  and F and F+width on dining and study.
- **Consolidated report: `reports/experiments/consolidated-report-2026-12-06.md`.**
  - Candidates: F (`hold_bsection`) plus width glide for work, dining and study; `fresh` for sleep.
  - D and D2 are dropped (they worsen joins).
  - Nothing is promoted.
- **Blind listening pack: `benchmarks/runs/listening-pack-2026-12-06/`.** It holds 28 clips, `sheet.md` and
  `key.json`. Open the key only after scoring.
- Dashboard restarted on current code (16:40).
- Research: minimum age and AI disclosure, checked at source. See vault
  `01 - Research/Eligibility and AI Disclosure 2026-12-06`.

## Session 7: autonomous production overhaul (2026-12-06 evening)

Results and measurements: `AUDIOFORGE_SYSTEM_STATUS.md` section 0. Component map with every path:
`PROJECT_MAP.md`. Obsidian: `AUDIOFORGE_OBSIDIAN_AUDIT.md`.

- Playback rebuilt and browser-tested (Range streaming, persistent player): `reports/playback-acceptance-2026-12-06.md`.
- Jobs: child-process renders, cancel inside a movement (0.5 s live), registry write retry, worker survives
  failures, warm import, no empty FLAC after a cancel.
- New modules: `app/core/library.py` (real file facts, previews, inventory), `app/core/knowledge.py`
  (vault graph), `app/composers/genres.py` (taxonomy and computed support matrix).
- Six dance presets (house, deep house, tech house, Afro house, gqom, UKG 2-step): 18 demos over 3 seeds,
  all pass QA, all six computed "Tested" (not listened to).
- Noise engine acceptance on its own: 8 of 8 pass (white, pink, brown, soft pink; 120 s loops).
- Voice repository audited, not installed. `voice-data/` git-ignored.
- Vault Command Centre: System Map, Music Engine, Genre Taxonomy, Instrument Library, Long-form,
  Voice Research, Licensing Register, Model Register, two research notes.
- New scripts: `scripts/audio_inventory.py`.
- Tests: 231 pass, 0 fail on the laptop (21:26).

Not done in session 7 (carry forward):

- Automation: batch, album and preset runs from the dashboard; album assembly (P4).
- Commercial research gaps: payout routes and fees to South Africa, other distributors' AI rules.
- Render speed: `_additive` is 102 s of a 136 s movement.
- The 8 h start delay (2 of 6 starts) is unexplained.

## What exists (code locations)

| Capability | Where | Notes |
|---|---|---|
| Procedural music, 10 styles | `app/composers/theory.py`, `synth.py` | `compose(loop=True)` drops intro/outro |
| Timbre v2 challenger | `synth.voice_v2`, `_chorus`, `_echo` | `music.timbre` = v1 (stable) or v2; v1 output is bit-identical |
| Seamless music loops | `synth.render(loop=True)` | tails folded onto the start, circular filters, no fades |
| Long-form sleep/study/work/dining | `app/core/longform.py`, `app.cli longform` | movements + crossfades, streamed 24-bit FLAC, exact duration |
| Ambient/sleep/noise/game engines | `app/engines/` | streaming chunked renders |
| Mastering, gates | `app/mastering/master.py`, `config/mastering-profiles.json` | new `background` profile (-20 LUFS) |
| Deep audit per release | `app/audio/audio_audit.py` -> `audit.json` | report-only advisories |
| Free agents (fail-closed) | `app/integrations/free_agent.py`, `config/free-model-registry.json` | Gemini 3.5 Flash-Lite + OpenRouter Nemotron :free |
| Agent benchmark | `scripts/agent_benchmark.py` | Gemini 11/11, Nemotron 9/11 |
| Dashboard | `app/dashboard/` | exact Origin/Host checks; long-form panel with bed, cancel |
| Render verification | `scripts/verify_renders.py` | reads actual masters/MP3s: duration, LUFS, TP, silence, join abruptness |
| A/B scripts | `scripts/timbre_ab.py`, `scripts/longform_ab.py` | results in `reports/experiments/` |
| Competitor facts | vault `01 - Research/Competitor Landscape 2026-12.md` | sourced; several prices UNVERIFIED |
| Improve loop | `app/core/improve.py` | every tunable tried; all rejected after stable-3 |

## Open work, in priority order

1. **Listen** (Thando): the demo collection, and the A/B pairs in Next Actions. Then decide v1 vs v2 timbre.
   v2 promotion needs your listening verdict on at least 3 styles (decision rule in vault Technical Decisions).
2. Transitions (sessions 5–6):
   - Experiments are done; the result is the consolidated report.
   - Thando scores the blind pack (`benchmarks/runs/listening-pack-2026-12-06/sheet.md`, instructions in the report).
   - Then wire the approved per-mode settings into the long-form defaults: one mode-to-setting map plus a pinning test.
   - Still untested: width glide on sleep and study; F over a full-length (1-8 h) piece.
   - Do not change a default without listening.
3. QA speed: float32 true peak landed in `d5936e0`. Benchmark render, encode and analyse on an idle CPU.
4. Gate gap: the `background` profile passed a study file with 81 s of silence (22.8 s at the start); only
   the sleep profile checks silence. Decide a sourced or explicitly product-defined rule (e.g. no silent run
   > 2 s in the body of music) before adding it; `verify_renders.py` reports silent runs meanwhile.
   (The sleep gate did block the pad-bug 8 h file: 7 % silence, 121 dB/100 ms rise.)
5. Focus style is very dark (centroid ~306 Hz, <2 % energy above 2 kHz in both timbres).
6. Synth speed: with the pad fixed, a 150 s sleep movement took 88 s while another session ran tests
   (saw bank 22 s after the wavetable change, chorus 15 s, render loop 15 s). Long-form demos ran at
   1.2-3.6x realtime; the 8 h sleep needs ~3-4 h. Next: float32 voice buffers, a cheaper chorus
   (one interpolated read per channel is already used; check np.interp cost vs a fractional-delay FIR).
7. Peak RAM reached 1.6 GB in one long-form run (laptop has 7.7 GB). Find which movement and why.
4. Composition depth: countermelodies and per-genre arrangement profiles (the engine shares one form
   template across styles today). New genres (house, techno, synthwave, dnb, jazz-inspired) need drum and
   harmony rules first; do not list a genre as supported before a listened-to demo exists.
5. Improve loop: add music-quality metrics that can see timbre (e.g. spectral balance targets per style)
   so it can evaluate generator code changes, not only the exhausted tunables.
6. Neural (optional): ACE-Step 1.5 is licence-OK (MIT card) but waits on Thando's download decision.

## Decisions only Thando can make

- Listening verdicts (all promotions of sound).
- ACE-Step 1.5 download (multi-GB; 7.7 GB RAM laptop).
- Stable Audio Open gated licence acceptance.
- Whether to rewrite history to drop a synthetic ID-shaped test number from commit `12be8b5` (force-push).
- Distributor choice (CD Baby refuses this content; DistroKid accepts with rules).

## Resume checklist

1. Read `AUDIOFORGE_SYSTEM_STATUS.md`, then re-check its job table against reality: running processes,
   file mtimes and log rows. A log file existing does not prove that a job is running.
2. `git status -sb; git log --oneline -5` in `C:\dev\thandofrans28-ship-it`; `gh pr checks 7`.
3. `.\.venv\Scripts\python.exe scripts\vault_check.py` must print `VAULT OK`.
4. `.\.venv\Scripts\python.exe -m pytest -q` (run in the background; ~5 min).
5. Before any commit: `py -3.12 scripts\check_no_personal_data.py; if ($LASTEXITCODE -ne 0) { exit 1 }`.
6. At the end of the session, update this file and `AUDIOFORGE_SYSTEM_STATUS.md`. Then run
   `scripts\vault_check.py --sync` and confirm it prints `VAULT OK`.
