# AUDIOFORGE system status

This is the authoritative operational report. It records what was measured, not what was planned.
Each section says when it was last checked. Re-check before acting on it: processes and files change.

Last full audit: 2026-12-06 15:00–15:30 SAST, by the Claude Code session on Thando's laptop.

Run the integrity check with `.venv\Scripts\python.exe scripts\vault_check.py`. It verifies the Obsidian copy and every commit hash named in this file.

## 00. Session 2026-12-12 (from the 12 Dec handoff)

Newest section; wins over everything below. Full detail: `OWNER_REPORT_2026-12-12.md`. Nobody listened to any audio.

- Done and verified: playback acceptance (48/48), live cancel timings, movement render 1.64× faster (identical output), cancelled renders out of the library, batch/album/presets with a dashboard tab (one live 3-track album), amapiano "Tested", source-checked research, backup inventory (no backup), Python audit, agents inventory, future-features ranking.
- Reports: `reports/playback-acceptance-2026-12-12.md`, `cancel-live-2026-12-12.md`, `noise-loop-join-2026-12-12.md`, `backup-audit-2026-12-12.md`, `python-audit-2026-12-12.md`, `future-features-ranking-2026-12-12.md`, `agent-performance.md` (12 Dec section).
- Open: everything needing ears (B1/B2), backup location (B3), voice licence (B4: OmniVoice weights are non-commercial), distributor (B5), minimised-tab playback in Thando's browser.
- Next build: reproducible projects (re-render from manifest seed + commit, compare hashes).

## 0. Overhaul, 2026-12-06 evening (17:00–21:30 SAST)

Section 00 above is newer. Where it disagrees with sections 1–8 below, this section wins.

### Playback (fixed, browser-tested)

Root causes, fix and the full test table: `reports/playback-acceptance-2026-12-06.md`. Summary:

- Media is served with HTTP Range (206, 416, HEAD) over keep-alive; one persistent `<audio>` element
  survives tab changes.
- Tested in the built-in browser: 20 s track to the end and auto-next; pause and resume; all 9 tabs clicked
  while playing; seek; 30 min, 60 min, 60 min FLAC and 8 h files start in 0.1–0.6 s and seek in under 0.8 s;
  a missing file shows "file not found on disk (404)".
- **Open:** 2 of 6 starts of the 8 h file took 9–11 s before `loadstart`. Not reproduced since.
  Hypothesis, not verified: the browser's connection pool was full.

### Jobs and cancel (fixed, live-tested)

| Bug found | Evidence | Fix | Measured after |
|---|---|---|---|
| Cancel took 1 min 53 s | Flag read only between movements; a movement renders for 136 s | `synth.render` polls the flag before every note, for long-form and music candidates | Live cancel 0.5 s (long-form); unit test for music |
| A job stayed "running" for ever and the worker thread died | `PermissionError [WinError 5]` from `os.replace` while a reader held the file | Retry the replace (150 × 20 ms); worker survives any job error | Tests `test_dashboard_media.py` |
| API took 2.7–15 s during a render | Render ran in the server process | Render runs in a child process at below-normal priority | `/api/jobs` median 0.062 s, `/api/health` 0.012 s, media read 0.031 s, during a render |
| First submit took 12.9 s | Cold import of `app.core.longform` (scipy) | Import warmed at server start | First submit 0.08 s after a restart (20:57) |
| Cancelled jobs left 0-byte FLACs | Audio inventory: 3 empty files (`longform-study-10min-s33/34/35`) | A cancel with nothing written deletes the empty file | Unit test; the 3 old files are kept and listed |

States: queued, running, done, failed, cancelled, died. A duplicate submit returns 409.

### Genre engine

- New presets: house, deep house, tech house, Afro house, gqom, UK garage 2-step. Drum kits with congas and
  a low tom, 16th-note swing, genre bass patterns. Taxonomy of 22 genres in `app/composers/genres.py`;
  vault note Genre Taxonomy.
- Support status is computed from the library, never typed by hand (`/api/genres`, dashboard Genres tab).
  "Tested" means 3 seeds rendered and passed QA plus a groove test. It does **not** mean anyone listened.
  Nothing is Production-ready until Thando approves a demo.
- Demo results (20:32–21:07, 60 s, 2 candidates each, seeds 1–3, log `logs/genre-demos.log`):
  **18 of 18 release-ready, every QA gate passed.** `/api/genres` now reports house, deep house, tech house,
  Afro house, gqom and UKG 2-step as **Tested**. Amapiano has a preset but no demo yet (Experimental).
  The older mood presets are Partial or Experimental (fewer than 3 seeds).

### Noise engine, tested on its own (21:27–21:33)

Four presets × seeds 1–2, 120 s seamless loops, 2 candidates each (`logs/noise-acceptance.log`).
**8 of 8 release-ready, every gate passed.** Each takes about 40 s.

| Preset | LUFS | True peak (dBTP) | LRA (LU) | Loop join ratio (limit 1.5) | Loop level step (dB) |
|---|---|---|---|---|---|
| white | −26.0 | −16.8 / −17.2 | 0.04 | 0.56 / 0.53 | 0.01 / 0.08 |
| pink | −26.0 | −15.2 / −15.1 | 0.07 | 0.78 / 0.59 | 0.08 / 0.18 |
| brown | −26.0 | −11.0 / −12.1 | 0.30 | **1.00** / 0.41 | 0.51 / 0.54 |
| soft pink | −26.0 | −14.0 / −14.8 | 0.41–0.46 | 0.55 / 0.44 | 0.11 / 0.17 |

Brown seed 1 has the largest join ratio (1.00): it passes, but it is the one to listen to at the loop point.

### Audio inventory

`reports/audio-inventory.md`, written by `scripts/audio_inventory.py` from the files themselves:
595 files, 28.8 GB at 21:35, after the genre demos and noise runs. Three problems, all 0-byte FLACs from
cancelled test runs (cause fixed, see the jobs table; the files are kept and listed). **None of it is backed
up off this laptop.**

### Obsidian

Real vault `C:\Users\thand\Obsidian\ThandoVault`, registered and open in Obsidian. AudioForge folder:
58 notes, 219/219 links resolved, 0 broken, 0 orphans. Full audit: `AUDIOFORGE_OBSIDIAN_AUDIT.md`.

### Voice

`C:\dev\_later\free-repos\VoiceStudio` audited, not installed: `reports/voice-repo-audit-2026-12-06.md`.
Default weights are CC-BY-NC (non-commercial). `voice-data/` is git-ignored. Nothing was recorded or sent.

## 1. Project state

| Item | Value | How verified |
|---|---|---|
| Branch | `claude/audioforge-local-recovery` | `git status` |
| Last pushed commit | `d5936e0` at audit time; since then `7a19e47`, `1fcf63a`, `407bd1c`, `32f2cc6` and the session-end commit (run `git log --oneline -8`) | `git rev-list` shows 0 ahead / 0 behind origin |
| PR #7 | Draft, open, not merged. CI `tests` passed on `d5936e0` (10:09 UTC) | `gh pr list`, `gh run list` |
| PR #6, PR #4 | Draft, untouched | `gh pr list` |
| Default engine | v1 timbre, `harmony="fresh"`, no width glide. Nothing has been promoted | code defaults |
| Uncommitted work at audit | 4 experiment report files (`reports/experiments/`) | `git status` |

### Uncommitted at audit time

The working tree held only experiment data written by the running jobs:

- `transition-ab-sleep.json`
- `transition-ab-work.json`
- `transition-ab-study.json`
- `variety-work.jsonl`

This session adds:

- `scripts/vault_check.py` and its test;
- `scripts/width_probe.py`;
- the `free_agent` prompt fix and its test;
- this file;
- the vault Command Centre.

## 2. Jobs (checked 15:01–15:08)

| Process | Purpose | Started | Status | CPU / RAM | Output | Next action |
|---|---|---|---|---|---|---|
| `scripts/transition_ab.py study 20 base,carry,carryhold 11 22` | Study harmony A/B | 13:55 | **Completed**: 6/6 rows, all gates pass | — | `benchmarks/runs/transition-ab/releases/tab-study-*`, `reports/experiments/transition-ab-study.json` | Analysed (section 4) |
| `transition_ab.py dining …` (same loop, PID 79040) | Dining harmony A/B | 15:01 | **Completed** ~15:45: 6/6, all gates pass | — | `tab-dining-*`, `transition-ab-dining.json`, `variety-dining.jsonl` | Analysed (section 4) |
| `transition_ab.py work 20 width,carryhold_width 11 22 33` | Stereo width-glide A/B | 14:15 | **Completed**: 6/6 rows, all gates pass | — | `tab-work-20-s*-width`, `…-carryhold_width` | Analysed (section 4) |
| `transition_ab.py work 20 hold_voicing,…,hold_bsection 11 22 33` | Harmony strategies C–F | earlier | **Completed**: 12/12 rows, all gates pass | — | `tab-work-20-s*-hold_*` | Analysed (section 4) |
| `transition_ab.py` queue: work D2 + F+width (3 seeds), dining F + F+width, study F (2 seeds) | Last experiment batch | 15:38 | **Completed** 16:30: 12/12 rows, all gates pass; registry shows 12 done | — | `tab-*-hold_develop_inner`, `tab-*-hold_bsection*`, `logs/transition-ab-*-q2.log` | Analysed: `reports/experiments/consolidated-report-2026-12-06.md` |
| `app.cli dashboard --port 8765` | Local dashboard, bound to 127.0.0.1 only | **Restarted 16:40** on current code (venv python). Old PID 25420 stopped after `/api/jobs` showed 0 active jobs | Running, idle | ~0 / small | <http://127.0.0.1:8765> | `/api/system` lists all registry jobs (12 seen) |
| `omniroute serve` (PIDs 26676, 26140) | Free-model gateway, bound to 127.0.0.1:20128 | 2026-12-05 08:08 | Running. Answered a test request at 15:20 | small | — | Keep |
| Two other `claude.exe` Code sessions (PIDs 19604, 23024) | Other Claude Code sessions | 2026-12-05 | Running | — | — | Not AudioForge jobs. Not touched |
| Scheduled tasks matching audio/forge/claude/omni | — | — | None found | — | — | — |

Hardware at audit:

- Intel i5-1135G7, Iris Xe integrated graphics, no discrete GPU;
- 7.74 GB RAM, **0.8–0.9 GB free** while two renders ran;
- CPU load 91 %;
- C: 80 GB free.

Rule from this audit: run **one heavy render at a time**. Two parallel 20-min renders left under 0.9 GB free.

## 3. Generated audio inventory (checked 15:05)

| Location | Content | Size | Status |
|---|---|---|---|
| `releases/demo-1…5-*` | Five acceptance demos: ambient, cinematic, electronic, game loop, underwater | 0.7 GB | AWAITING_HUMAN_APPROVAL |
| `releases/demo-long-{study-30,work-60,dining-60,sleep-480}min` | Long-form demos, the 8 h sleep demo included | 6.7 GB | AWAITING_HUMAN_APPROVAL |
| `releases/accept-*`, `exp-*`, `ambient-*`, `longform-work-2min-s77` | Earlier acceptance and experiment outputs | 1.1 GB | AWAITING_HUMAN_APPROVAL |
| `releases/_superseded-padbug-2026-12-05` | Renders made before the pad fix. Kept, not deleted | 4.3 GB | superseded |
| `benchmarks/runs/transition-ab/releases/` | 44 A/B renders: work, sleep, study, plus dining in progress | ~7 GB | experiment |
| Other `benchmarks/runs/*` | Held-out and brief benchmark sets | ~0.6 GB | experiment |

Total: `releases/` 12.4 GB, `benchmarks/runs/` 7.6 GB. All of it is git-ignored. **None of it is backed up off this laptop.**

## 4. Experiment results so far

All renders are 20 min and pass their profile gates (work −20 LUFS, LRA 1.9–2.6 LU). The join score is the percentile of the join window among windows at least 60 s from any join: 50 means a join is no more abrupt than the rest of the track; lower is smoother.

### Join continuity (median percentile at the 15 s scale, combined / chroma)

| Variant | Work (3 seeds) | Study (2 seeds) | Sleep (2 seeds) |
|---|---|---|---|
| base | 9.4 / 98.1 | 66.7 / 76.8 | 47.5 / 40.0 |
| carry | 1.2 / 95.8 | 28.2 / 70.7 | 51.0 / 31.1 |
| carryhold | 1.0 / 50.2 | 27.9 / 61.8 | 49.7 / 25.1 |
| C hold_voicing | 1.2 / 54.6 | — | — |
| D hold_develop | **16.0** / 55.3 | — | — |
| E hold_modulate | 1.0 / 32.7 | — | — |
| F hold_bsection | 1.8 / 20.2 | — | — |

- D (hold_develop) makes joins worse. Leaving a layer out for a whole movement makes the texture jump at the crossfade.
- E and F score lower because harmony changes more *inside* movements. They do not make the joins themselves smoother.

### Variety (medians)

Work mode, symbolic plus acoustic. `reports/experiments/variety-work.jsonl`:

| Metric | base | carry | carryhold | C voicing | D develop | E modulate | F bsection |
|---|---|---|---|---|---|---|---|
| Distinct chords | 14 | 13 | 8 | 8 | 8 | 13 | 12 |
| Chord-transition diversity | 0.100 | 0.092 | 0.065 | 0.065 | 0.065 | 0.092 | 0.098 |
| Harmony repeats material ≥ 2 min earlier (share of 30 s windows) | 0.25 | 0.72 | 0.94 | 0.89 | 0.78 | 0.81 | **0.67** |
| New melody 4-grams/min, last third | 39 | 37 | 35 | 35 | 35 | 33 | 34 |
| Instrumentation changes / 10 min | 2 | 2 | 2 | 2 | 4 | 2 | 2 |
| Dynamics std (dB, 30 s) | 0.51 | 0.51 | 0.49 | 0.49 | 0.79 | 0.49 | 0.50 |

Sleep and study use 2 seeds each. `reports/experiments/variety-sleep-study.jsonl`:

| Metric | sleep base / carry / carryhold | study base / carry / carryhold |
|---|---|---|
| Distinct chords | 12.5 / 10 / 7 | 14 / 12.5 / 9.5 |
| Harmony repeat share | 0.15 / 0.20 / 0.46 | 0.19 / 0.42 / 0.53 |
| New melody 4-grams/min, last third | 0 / 3 / 3 | 14 / 14.5 / 21 |

### Stereo width glide (work, 3 seeds)

Source: `reports/experiments/width-work.jsonl`, `scripts/width_probe.py`.

| | Join width step, median | Join width step, max | Median width | L/R correlation | Mono loss |
|---|---|---|---|---|---|
| base | 1.7–2.9 dB | 5.0–10.5 dB | −13.0 to −16.5 dB | 0.91–0.96 | −0.1 to −0.2 dB |
| width glide | 0.4–1.4 dB | 2.6–4.8 dB | −13.5 to −16.5 dB | 0.92–0.96 | unchanged |
| carryhold | 1.9–2.6 dB | 3.0–8.2 dB | −12.6 to −17.0 dB | 0.90–0.96 | unchanged |
| carryhold + glide | 0.8–1.2 dB | 2.0–2.7 dB | −13.5 to −17.0 dB | 0.92–0.96 | unchanged |

- The glide removes the 5–10 dB width-step outliers. The largest step left is 4.8 dB, inside the ±4–5 dB ordinary within-movement variation.
- Median width narrows by at most 0.9 dB (seed 11). Mono compatibility was already good and is unchanged.

### Interpretation

These are hypotheses, pending listening:

- **Sleep**: keep `fresh` (base). **Correction (16:45):** an earlier version of this line said carryhold leads. Sleep joins are never more abrupt than the rest (combined ≈ 50 for every variant), so there is nothing to fix. Carryhold cuts distinct chords from 12.5 to 7 and gains nothing measurable.
- **Study**: carry or carryhold. Both cut the study join score from 67 to 28. Carryhold keeps more new melodic material late in the track (21 against 14), so it is not obviously more monotonous.
- **Work**: carryhold has the smoothest joins but repeats harmony in 94 % of windows. F (hold_bsection) keeps carryhold's joins and brings back base-level chord variety. It is the best balance measured. Listening must decide.
- **Dining** (2 seeds): same pattern as work. Base joins are at the 98th percentile for harmony; carryhold brings that to 20 but uses only 8 distinct chords (base 14.5). Dining's goal is richer harmony, so F (hold_bsection) is the candidate to test next.
- Width glide is a candidate default for every mode once confirmed by ear. It cuts outliers without narrowing the mix.

Final per-mode candidates (F + width glide for work, dining and study; base for sleep) are in `reports/experiments/consolidated-report-2026-12-06.md`, with the blind listening pack in `benchmarks/runs/listening-pack-2026-12-06/`.

Nothing is promoted. v1/fresh stays the default until Thando listens.

## 5. What is broken or missing

| # | Problem | Evidence | Fix status |
|---|---|---|---|
| 1 | The dashboard job list was in memory only (`JOBS` in `app/dashboard/server.py`). Renders started from the CLI or scripts were invisible to it, and a restart lost all job history. | Code read; the A/B jobs above were not visible | **Fixed** this session: `app/core/jobs.py`, a persistent registry in `logs/jobs/` (details below the table) |
| 2 | The running dashboard (started 2026-12-05 21:18) ran code older than `d5936e0` | Process start time | **Fixed** 16:40: restarted on current code; `/api/system` answers |
| 3 | `free_agent --file F "question"` silently dropped the question | Gemini replied "you didn't include a question" | **Fixed** this session (`build_prompt`, test) |
| 4 | `AUDIOFORGE/CLAUDE.md` said no verified-free routes exist; the registry lists 2 | `config/free-model-registry.json` | **Fixed** this session |
| 5 | No off-laptop backup of 20 GB of audio | Inventory | Thando's decision: external drive or cloud |
| 6 | No full local test run since the renders began; CPU busy | — | **Done**: 202 passed in 292 s on an idle CPU (after the dining job) |
| 7 | Vault content lacked session 5/6 results, although the files matched | `vault_check.py` passed on bytes | Updated this session (Command Centre) |
| 8 | Research agents overran their budget slightly: 23/20, 27/25 and 31/20 tool uses, counting searches and fetches together | Agent reports | Noted. Tighter limits next time |

### How to see jobs now

Every render started by `app.cli produce`, `app.cli longform`, `app.cli demo`, `scripts/transition_ab.py` or the dashboard is registered in `logs/jobs/<id>.json`. Each record holds the state, pid, last 50 progress lines and outputs.

- `python -m app.cli jobs` lists every job with free RAM and disk.
- The dashboard section "All jobs on this machine" shows the same list.
- A job whose process is gone shows as **died**, never as running.
- Cancel with `python -m app.cli jobs --cancel ID` or the dashboard button. Long-form jobs stop within about a second, inside a movement (section 0; earlier they stopped only between movements).
- A second heavy job is refused while one runs, and none starts with less than 3 GB of memory headroom. On Windows, headroom is the remaining commit charge: RAM plus page file. `AUDIOFORGE_ALLOW_PARALLEL=1` overrides both.
- **Correction (same session):** the first version required 1.5 GB of free *physical* RAM. With nothing rendering the laptop has only 0.7-0.9 GB free, so that rule would have blocked every render, and renders do complete at that level (they page). A process fails when commit runs out (7.4 GB headroom here), not when physical RAM is low. The 3 GB limit is twice the largest measured render peak, 1.57 GB RSS.
- Jobs started before this change, such as the dining A/B, are not in the registry.

## 6. Agents actually used this session

| Agent | Model | Task | Result | Verified by |
|---|---|---|---|---|
| Claude subagent ×3 | Haiku | Distribution, audience and monetisation, tool licences (web, read-only) | 3 markdown reports with source URLs and an unverified list | Main session read every report and kept only primary-sourced claims (vault `01 - Research`) |
| `researcher` subagent | Haiku | Distributor age/residency, Spotify functional audio, AI disclosure (20-call budget, kept: 20/20) | Tables with VERIFIED/UNVERIFIED status | Main session re-read DistroKid terms, Amuse terms and both YouTube pages in the browser; corrected one misreading (Amuse's 10-releases cap is for all uploads, not AI only) |
| OmniRoute `gemini/gemini-3.5-flash-lite` | Gemini (verified-free, cost 0, 20 s) | Review `scripts/vault_check.py` | 1 valid bug (`[[Note.md]]` link form), fixed | Main session reproduced it in a test |

Not used:

- Sonnet: the session itself runs on Opus.
- Nemotron: low measured accuracy, so second opinions only.

The core engine needs no agent and no network.

## 7. Next priorities

1. **P1 (done)**: every experiment rendered and measured; consolidated report and blind listening pack written. **Waiting on Thando's listening scores.**
2. **P2 (done)**: persistent job registry; dashboard restarted on current code; memory-headroom guard.
3. **P2**: QA timing benchmark (render, encode, analyse) on an idle CPU. Not yet run.
4. **P3**: after listening, wire the approved per-mode settings into the long-form defaults (one map plus a pinning test). Test width glide on sleep and study.
5. **P6 (partly done)**: minimum age and guardian consent verified for DistroKid and Amuse; YouTube's gen-AI disclosure scope verified (vault `Eligibility and AI Disclosure 2026-12-06`). Still open: payout routes, fees and prices to South Africa, and the other distributors' AI rules. Firecrawl's free daily credits ran out; use the browser pane.

Added by the overhaul (section 0), in order:

6. (Done 21:33) Noise engine acceptance: 8 of 8 pass, section 0.
7. Automation from the dashboard: batch, album (P4) and preset runs, with metadata.
8. Render speed: additive pad synthesis is 102 s of a 136 s movement.
9. Commercial research gaps: payout routes and fees to South Africa; other distributors' AI rules.
10. Explain or reproduce the 9–11 s start of the 8 h file.

## 8. Decisions only Thando can make

- Listen to the 18 genre demos (house, deep house, tech house, Afro house, gqom, UKG). A genre becomes
  Production-ready only after that.
- Install VoiceStudio or not; if yes, accept non-commercial weights or pick a commercially licensed model.
- Listen to the A/B renders and choose a default per mode.
- Choose a backup location for 20 GB of audio.
- Choose a distributor, after the open research gaps close.
- Approve any merge, publication, paid service or gated licence.
