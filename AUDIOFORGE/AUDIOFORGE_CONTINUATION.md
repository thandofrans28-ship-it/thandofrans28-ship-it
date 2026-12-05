# AUDIOFORGE continuation

Read this first in every new session, then run the "Resume checklist". Keep it current at the end of each
session. Facts here were true when written; verify before building on them.

## Where things stand (2026-12-05, end of session 3 on the laptop)

- Branch `claude/audioforge-local-recovery`, draft PR #7 stacked on draft PR #6 (#6 untouched at `0e4ee76`).
  Last pushed commit `9743ec8`. CI green on `ea490b7`; re-check on the newest head.
- Stable settings `stable-3` (v1 timbre). Rollback copies in `config/history/`.
- Tests: 156 pass locally (`.\.venv\Scripts\python.exe -m pytest -q`, ~4-5 min on the laptop).
- Running when this was written: `scripts/render_demo_collection.py` (log `logs/demo-collection.log`): five short
  v2 demos, then long-form study 30 min, work 60 min, dining 60 min, sleep 480 min. Outputs in
  `releases/demo-*` and `releases/demo-long-*`. If the log does not end in "collection: done", rerun the
  missing jobs (`--long-only` skips the short demos).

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
| Dashboard | `app/dashboard/` | exact Origin/Host checks; no long-form controls yet |
| Improve loop | `app/core/improve.py` | every tunable tried; all rejected after stable-3 |

## Open work, in priority order

1. **Listen** (Thando): the demo collection, and the A/B pairs in Next Actions. Then decide v1 vs v2 timbre.
   v2 promotion needs your listening verdict on at least 3 styles (decision rule in vault Technical Decisions).
2. Long-form sleep: add an optional continuous ambient bed (rain/brown noise via `ambient.render_soundscape`,
   which already streams) under the movements; measure boundary steps again.
3. Dashboard: long-form controls (mode, duration presets, progress, cancel), wired to `produce_longform`
   in the existing job queue. Keep the `_trusted` checks.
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
