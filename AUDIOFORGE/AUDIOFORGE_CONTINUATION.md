# AUDIOFORGE continuation

Read this first in every new session, then run the "Resume checklist". Keep it current at the end of each
session. Facts here were true when written; verify before building on them.

## Where things stand (2026-12-05, session 4 on the laptop)

- Branch `claude/audioforge-local-recovery`, draft PR #7 stacked on draft PR #6 (#6 untouched at `0e4ee76`).
  CI green on `f12c7fe`; re-check on the newest head.
- Stable settings `stable-3` (v1 timbre). Rollback copies in `config/history/`. Long-form now also defaults to v1.
- Tests: 180 pass locally, 0 fail, 0 skip (~11 min on the laptop while other renders run).
- Session 4 found and fixed, by checking the actual rendered files:
  - v2 pad was a DC constant (silent after the high-pass): 22.8 s and 44.1 s silent stretches in the study demo.
    The first demo collection is invalid and kept only for the record in `releases/_superseded-padbug-2026-12-05/`.
  - Game loop failed its 3 dB join gate (8-10 dB): loops now start at the steadiest point of bar 1.
  - Long-form continuity rules (style kept p=0.7, tempo drift <=3 BPM, intro/outro only at the ends):
    join level steps ~2.3 -> ~1.0 dB, but joins still rank ~90th percentile of abruptness. Not solved.
  - Optional ambient bed (`--bed`, sleep/noise presets only); fades clamped to 25 % of short pieces.
  - QA click detector: O(n*w) convolution replaced by an exact cumulative-sum mean (equality test pinned).
- Demo collection complete (2026-12-06 04:45, log ends "collection: done"). All nine in `releases/demo-*`,
  all AWAITING_HUMAN_APPROVAL, gates PASS, each long-form verified from the file (`scripts/verify_renders.py`).
  8 h sleep (v2, continuity, bed `sleep_brown_rain`): 28800.0 s exact, PCM_24, -29.33 LUFS, TP -15.86 dBTP,
  silence only in the 5.7 s fade-in and 20.5 s fade-out, MP3 matches, max join step 1.19 dB, but join
  abruptness median percentile 97 (joins still the most detectable moments). Render 4 h 35 min (1.78x
  realtime) + QA 40 min + verify 30 min, peak RAM 1.32 GB. 8 h is feasible on the laptop, overnight only.
- No background jobs running for AUDIOFORGE.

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
2. Long-form joins are still detectable (scripts/longform_ab.py, verify_renders "abruptness percentile").
   Hypotheses to test one at a time: shorter, downbeat-aligned crossfades for drum styles (10 s of two
   unsynced grooves); carry the motif across movements; change style only at a key change. Measure with
   the bed on and off.
3. QA of an 8 h file is slow: `resample_poly` 4x true peak is ~47 % of analyse() time. Options: float32
   blocks, or a cheaper inter-sample peak estimate validated against the current numbers.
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

1. `git status -sb; git log --oneline -5` in `C:\dev\thandofrans28-ship-it`.
2. `gh pr checks 7`.
3. Read `logs/demo-collection.log` and the newest `releases/*/manifest.json`.
4. `.\.venv\Scripts\python.exe -m pytest -q` (run in the background; ~5 min).
5. Before any commit: `py -3.12 scripts\check_no_personal_data.py; if ($LASTEXITCODE -ne 0) { exit 1 }`.
6. Update this file and the vault dashboard at the end of the session.
