# AUDIOFORGE system status

This is the authoritative operational report. It records what was measured, not what was planned.
Each section says when it was last checked. Re-check before acting on it: processes and files change.

Last full audit: 2026-12-06 15:00–15:30 SAST, by the Claude Code session on Thando's laptop.

Run the integrity check with `.venv\Scripts\python.exe scripts\vault_check.py`. It verifies the Obsidian copy and every commit hash named in this file.

## 1. Project state

| Item | Value | How verified |
|---|---|---|
| Branch | `claude/audioforge-local-recovery` | `git status` |
| Last pushed commit | `d5936e0` (variety probe, hold_* experiments, width glide, faster QA) | `git rev-list` shows 0 ahead / 0 behind origin |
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
| `app.cli dashboard --port 8765` (PID 25420) | Local dashboard, bound to 127.0.0.1 | 2026-12-05 21:18 | Running, idle | ~0 / small | <http://127.0.0.1:8765> | Restart it to load code committed since then. It cannot see CLI/script jobs (section 5) |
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

- **Sleep**: carryhold leads. Sleep joins were never more abrupt than the rest (combined ≈ 50). Carryhold halves join chroma change, and harmony repeats rise only to 0.46.
- **Study**: carry or carryhold. Both cut the study join score from 67 to 28. Carryhold keeps more new melodic material late in the track (21 against 14), so it is not obviously more monotonous.
- **Work**: carryhold has the smoothest joins but repeats harmony in 94 % of windows. F (hold_bsection) keeps carryhold's joins and brings back base-level chord variety. It is the best balance measured. Listening must decide.
- **Dining** (2 seeds): same pattern as work. Base joins are at the 98th percentile for harmony; carryhold brings that to 20 but uses only 8 distinct chords (base 14.5). Dining's goal is richer harmony, so F (hold_bsection) is the candidate to test next.
- Width glide is a candidate default for every mode once confirmed by ear. It cuts outliers without narrowing the mix.

Nothing is promoted. v1/fresh stays the default until Thando listens.

## 5. What is broken or missing

| # | Problem | Evidence | Fix status |
|---|---|---|---|
| 1 | The dashboard job list was in memory only (`JOBS` in `app/dashboard/server.py`). Renders started from the CLI or scripts were invisible to it, and a restart lost all job history. | Code read; the A/B jobs above were not visible | **Fixed** this session: `app/core/jobs.py`, a persistent registry in `logs/jobs/` (details below the table) |
| 2 | The running dashboard (started 2026-12-05 21:18) runs code older than `d5936e0` | Process start time | Restart it when no job runs from it |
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
- Cancel with `python -m app.cli jobs --cancel ID` or the dashboard button. Long-form jobs stop between movements.
- A second heavy job is refused while one runs, and none starts with less than 3 GB of memory headroom. On Windows, headroom is the remaining commit charge: RAM plus page file. `AUDIOFORGE_ALLOW_PARALLEL=1` overrides both.
- **Correction (same session):** the first version required 1.5 GB of free *physical* RAM. With nothing rendering the laptop has only 0.7-0.9 GB free, so that rule would have blocked every render, and renders do complete at that level (they page). A process fails when commit runs out (7.4 GB headroom here), not when physical RAM is low. The 3 GB limit is twice the largest measured render peak, 1.57 GB RSS.
- Jobs started before this change, such as the dining A/B, are not in the registry.

## 6. Agents actually used this session

| Agent | Model | Task | Result | Verified by |
|---|---|---|---|---|
| Claude subagent ×3 | Haiku | Distribution, audience and monetisation, tool licences (web, read-only) | 3 markdown reports with source URLs and an unverified list | Main session read every report and kept only primary-sourced claims (vault `01 - Research`) |
| OmniRoute `gemini/gemini-3.5-flash-lite` | Gemini (verified-free, cost 0, 20 s) | Review `scripts/vault_check.py` | 1 valid bug (`[[Note.md]]` link form), fixed | Main session reproduced it in a test |

Not used:

- Sonnet: the session itself runs on Opus.
- Nemotron: low measured accuracy, so second opinions only.

The core engine needs no agent and no network.

## 7. Next priorities

1. **P1**: finish dining, run the variety probe on it and write the consolidated experiment report. Build a listening pack with short excerpts around joins for base, carryhold, F and width glide.
2. **P2 (done)**: persistent job registry. Next: restart the dashboard on current code once no job runs from it.
3. **P2**: run the full test suite on an idle CPU.
4. **P3**: render D2 `hold_develop_inner` (thinning only in inner sections; built and tested), F plus width glide on work, and F on study and dining.
5. **P6**: close the research gaps — distributor South Africa payouts and minimum age; Spotify rules for functional/ambient tracks; whether procedural music counts as "AI" for disclosure.

## 8. Decisions only Thando can make

- Listen to the A/B renders and choose a default per mode.
- Choose a backup location for 20 GB of audio.
- Choose a distributor, after the open research gaps close.
- Approve any merge, publication, paid service or gated licence.
