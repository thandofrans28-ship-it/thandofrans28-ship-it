# AUDIOFORGE project map

Audited 2026-12-06 from `git ls-files` and the working tree.

- Root: `C:\dev\thandofrans28-ship-it\AUDIOFORGE`, a subfolder of the public repository `thandofrans28-ship-it`.
- Branch: `claude/audioforge-local-recovery`. Draft PR #7 stays a draft.
- Python: the venv at `.venv\Scripts\python.exe`.

## Entry points

| What | Path | How |
|---|---|---|
| CLI (every feature) | `app/cli.py` | `python -m app.cli produce / longform / qa / demo / improve / status / list / jobs / approve / reject / dashboard / stop` |
| Dashboard (studio) | `app/dashboard/server.py`, `app/dashboard/index.html` | `python -m app.cli dashboard` → http://127.0.0.1:8765 |
| Windows launchers | `run.ps1`, `stop.ps1` (`run.sh`, `stop.sh` for Linux) | `.\run.ps1 -Mode dashboard\|demo\|produce\|improve\|test\|status` |
| Tests | `tests/` | `python -m pytest` |

## Application code (`app/`)

| Component | Path | Role |
|---|---|---|
| Pipeline | `app/core/pipeline.py` | brief → plan → candidates → QA → select → master → rights → media → package. It checks for cancel before every candidate and before packaging. |
| Long-form | `app/core/longform.py` | Hours of sleep, study, work and dining music, streamed to FLAC in movements. It does not loop a short file. |
| Job registry | `app/core/jobs.py` | JSON records in `logs/jobs/`. States: queued, running, done, failed, cancelled, died. Each record has a stage and a real fraction of the work. It holds the cancel flag, the 3 GB headroom guard and per-process RAM and CPU. |
| Library | `app/core/library.py` | Real file facts per release: format, bit depth, sample rate, duration, size. Previews are encoded once. It also builds the audio inventory. |
| Knowledge | `app/core/knowledge.py` | Vault location, Obsidian registration, and the link graph: broken links, orphans, placeholders, hubs. |
| DSP helpers | `app/core/dsp.py` | Filters, envelopes, panning, reverb. |
| File I/O | `app/core/io.py` | Audio, PNG, hashes, `ROOT`. |
| Rights | `app/core/rights.py` | Dependency and asset registers, per-release audit. |
| Improvement loop | `app/core/improve.py` | Bounded experiments on the `tunable` keys only. |
| Theory and composition | `app/composers/theory.py` | Presets, progressions, motifs, form, bass patterns, drum kits. Dance-genre presets were added 2026-12-06. |
| Synth | `app/composers/synth.py` | Original voices (additive, FM, Karplus-Strong), drums, congas and toms, a mixer, 8th and 16th swing. |
| Genre taxonomy | `app/composers/genres.py` | Genre tree with sourced tempos. The support matrix status is computed from the library. |
| Engines | `app/engines/ambient.py`, `game.py`, `presets.py` | Ambient, sleep and noise soundscapes (brown, pink, white noise); procedural game-audio assets. |
| QA | `app/audio/analysis.py`, `app/audio/audio_audit.py` | Loudness, true peak, LRA, clicks, loops; deep audit. |
| Mastering | `app/mastering/master.py` + `config/mastering-profiles.json` | Profiles and quality gates. |
| Export | `app/export/export.py` | MIDI, MP3, video, metadata. |
| Visuals | `app/visualisation/visuals.py` | Artwork, spectrograms, video. |
| Integrations | `app/integrations/free_agent.py`, `status.py` | Fail-closed client for verified-free OmniRoute routes; R0 status report. |

## Configuration (`config/`)

- `stable.json`: the current v1 baseline. Earlier baselines: `history/stable-1.json`, `history/stable-2.json`.
- `mastering-profiles.json`: profiles `background`, `sleep`, `ambient`, `noise`, `music`, `game_sfx`, `game_loop`.
- `improvement-policy.json`: the keys the improvement loop may change.
- `asset-registry.json`, `dependency-register.json`: rights registers. UNVERIFIED means blocked.
- `free-model-registry.json`: the only external model routes allowed, those with `verified_free: true`.

## Scripts (`scripts/`)

| Script | Purpose |
|---|---|
| `run_experiment.py` | Runs briefs through the pipeline, then deep-audits each master. |
| `longform_ab.py`, `transition_ab.py`, `timbre_ab.py` | Controlled A/B runs. |
| `transition_probe.py`, `variety_probe.py`, `width_probe.py` | Measurements on rendered releases. |
| `experiment_report.py` | Rebuilds the tables from saved data. |
| `listening_pack.py` | Blind listening pack. |
| `render_demo_collection.py` | Renders the demos one at a time. |
| `verify_renders.py` | Independent check of rendered files. |
| `vault_check.py` | Compares the repository vault with the Obsidian vault (`--sync`). |
| `audio_inventory.py` | Writes `reports/audio-inventory.md` from the audio files themselves. |
| `agent_benchmark.py` | Benchmarks the free routes. |
| `guard.py` | PreToolUse hook: blocks commands that could spend money or publish. |

## Data (git-ignored; never committed)

| Folder | Contents |
|---|---|
| `releases/<job>/` | One folder per release: `manifest.json`, master (FLAC or WAV), MP3 preview, artwork, MIDI, video, QA. |
| `releases/_superseded-padbug-2026-12-05/` | Superseded renders with no manifest. Kept for rollback and comparison. |
| `benchmarks/runs/` | Experiment renders, including `listening-pack-2026-12-06/` (clips, `sheet.md`, `key.json`). |
| `production/` | Production outputs. |
| `logs/jobs/` | The job registry. |
| `logs/dashboard.log` | Dashboard output. |
| `logs/production.jsonl` | Pipeline event log. |

## Reports and docs (committed)

| Path | Contents |
|---|---|
| `AUDIOFORGE_SYSTEM_STATUS.md` | System status. |
| `AUDIOFORGE_CONTINUATION.md` | Continuation notes for the next session. |
| `reports/experiments/` | Results, with `consolidated-report-2026-12-06.md`. |
| `reports/playback-acceptance-2026-12-06.md` | P0 playback diagnosis, browser results, manual test. |
| `reports/audio-inventory.md` | Every audio file with its real properties. |
| `reports/audio-audit/` | Deep audits. |
| `reports/test-results.md` | Test results. |
| `reports/limitations.md` | Known limitations. |

## Knowledge vault

- Repository copy: `vault/AI Music Production Generator/`.
- Obsidian copy: `C:\Users\thand\Obsidian\ThandoVault\40-Projects\AI Music Production Generator\`.
- Home note: `00 - Command Centre/AudioForge Index.md`.
- Keep the two copies in step with `scripts/vault_check.py --sync`.
- Large audio stays outside the vault.

## Tests (`tests/`)

| Test file | What it pins |
|---|---|
| `test_audioforge.py` | Pipeline, engines, dashboard endpoints and stop. |
| `test_dashboard_media.py` | Range streaming, MIME types, queue, cancel. |
| `test_dashboard_security.py` | Host, Origin and content-type checks. |
| `test_jobs.py` | Job registry. |
| `test_library_knowledge.py` | Library scan and vault graph. |
| `test_genres.py` | Groove pins and matrix status rules. |
| `test_longform.py` | Long-form rendering. |
| `test_harmony_variation.py` | Harmony variation. |
| `test_width_glide.py` | Width glide. |
| `test_transition_metric.py` | Transition metric. |
| `test_synth_v2.py` | Synth v2 and seamless loops. |
| `test_audio_audit.py` | Audit numbers. |
| `test_true_peak_float32.py` | True peak in float32. |
| `test_free_agent.py` | Free-agent client fails closed. |
| `test_vault_check.py` | Vault check. |
| `test_listening_pack.py` | Listening pack. |
