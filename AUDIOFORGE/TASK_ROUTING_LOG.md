# Task routing log

## 2026-12-06 22:10 SAST: Overnight autonomous development mission (review at 07:00, 7 Dec 2026)

Source: Thando's prompt "AUDIOFORGE — OVERNIGHT AUTONOMOUS DEVELOPMENT MISSION" (about 28 000 characters,
sections 1–20). It is too long to keep verbatim here. Every requirement and restriction is listed below,
numbered by the prompt's sections. **A resumed session works from this list.** Mark each item with its
status and evidence (file, test, measurement, commit). Never mark an item done when only a plan exists.

Status values: TODO · DOING · DONE (evidence) · PARTIAL (what is left) · BLOCKED-OWNER (why) · NOT-DONE (why).

### Owner answers given at 22:05 (before sleeping)

- **VoiceStudio: install the app and download the default weights**, for non-commercial testing only.
  Install by hand in its own venv. Do not use the pipe-to-shell installer. Decline telemetry. Set no
  paid-API keys. Do not record, train on or upload any voice. Mark outputs not for commercial use. This
  overrides the prompt's "do not install" default.
- **Auto-resume:** one-time scheduled tasks at 00:30 and 03:30 (fallback); keep the laptop awake.
- **Model:** keep the model in use now (Opus), "so that memory stays consistent".
- Also said: "use subagents to the best of your advantage… I give you all permission." The standing
  rules still apply: the main session reviews every subagent result; design and code stay in the main
  session; no workflows.

### Standing restrictions (sections 2, 18, 19, plus earlier prompts)

| # | Restriction |
|---|---|
| R1 | R0 spend. No paid API, model, GPU or fallback. Unknown routes are blocked. |
| R2 | Do not publish, create distribution accounts or commit to a payment. |
| R3 | Do not merge PR #7 (or #6). Never force-push. Do not rewrite history (the declined rewrite stays declined). |
| R4 | Do not delete releases or old versions. Do not overwrite files. |
| R5 | Keep stable v1 (fresh harmony) unchanged unless the change is a reversible experiment. |
| R6 | Block commercial use of uncertain assets until verified. |
| R7 | Voice: no recording, no training, nothing sent anywhere. Voice data stays in git-ignored `voice-data/`. |
| R8 | Backup: audit only. No cloud upload of private files. No large copy that could fill the system disk. |
| R9 | Never send secrets or voice data to free online models. Protect credentials and local config. |
| R10 | Sequential heavy renders only, memory-aware. Small test renders first. Keep the laptop usable. |
| R11 | Never claim listening, production-readiness, commercial usability, a backup or a sync that did not happen. Technical QA ≠ musical approval. |
| R12 | Do not loosen any quality gate to make output pass. |
| R13 | Do not modify unrelated vault folders (Roblox, personal). No duplicate notes. |
| R14 | No new dependency without checking its licence and install cost. |
| R15 | No claim that an agent ran unless it did. The main session validates delegated work. Avoid parallel edits of shared files. |
| R16 | Privacy check `py -3.12 scripts\check_no_personal_data.py` (repo root) must pass before every commit. No Co-Authored-By line. Public repo. |
| R17 | Mashup studio stays a separate roadmap item, using only original, public-domain or licensed material. |

### Requirements

| # | Section | Requirement | Status |
|---|---|---|---|
| 1.1 | 1 | Independently verify every reported fact in section 1 (commit, PR, tests, dashboard, inventory, vault counts, demos, noise). | PARTIAL (12 Dec): git, tests (232+5 pass) and files checked at session start; no written verification record |
| 1.2 | 1 | Keep the 17 outstanding tasks tracked until resolved: batch; album; dashboard presets; metadata; SA payout research; fees; other distributors' AI policies; long-form speed; 8 h start delay; listening to the 18 genre demos (owner); listening to the blind pack (owner); VoiceStudio licence (owner); backup of 28.8 GB; more genres; engine improvement; full automation; visuals and usability. | PARTIAL: listed here; real per-item status in HANDOFF_2026-12-12.md section 3 |
| 2.1 | 2 | Write `OWNER_DECISIONS_PENDING.md`, separating blocking from non-blocking decisions. Continue all safe work. | DONE (`01cc108`, OWNER_DECISIONS_PENDING.md) |
| 3.1 | 3 | Phase zero: inspect git, status, remote, PR #7, CI, test suite, processes, background jobs, dashboard health, releases, experiments, vault, continuation docs, research, scripts. Verify output files, not job records. | DONE (`01cc108`) |
| 3.2 | 3 | Create a timestamped checkpoint. Update status and continuation before substantial work. | DONE (`01cc108`) |
| 4.1 | 4.1 | 8 h start delay: repeatable tests covering file access, disk I/O, Range handling, browser buffering, server startup, size, encoding, concurrency and metadata. Keep the current player. Accept: reliable short and long playback, seeking, no interruption, clear errors, no excess browser memory. | PARTIAL: diagnosed as browser background-tab throttling (server answers <2 s); watchdog in index.html (`187672a`); acceptance re-run pending |
| 4.2 | 4.2 | Live dashboard cancel tests: queued, running render, long-form, encoding (where safe), recovery after cancel. Cancelled files must never enter the completed library. | TODO (draft script only) |
| 4.3 | 4.3 | Long-form performance: profile first (the 102 s of 136 s step); optimise with evidence; compare output quality before and after each change; reproducible benchmark. | PARTIAL: `_additive` 658 -> 337 ms per call, max diff 5.7e-11 (`187672a`); no whole-movement before/after benchmark |
| 4.4 | 4.4 | Audio QA reliability and efficiency: true peak, loudness, clipping, DC, spectral balance, width, mono, transitions, repetition, silence, integrity, loops. Gates unchanged; benchmark definitions pinned and documented. | TODO |
| 5.1 | 5.1 | Batch: several genres and presets, track count, per-track duration, seed variation, common theme, queue, monitor, cancel one, cancel all, safe resume, export, duplicate prevention, batch-to-file tracking. In the dashboard, no scripts needed. | TODO (design in handoff section 4) |
| 5.2 | 5.2 | Album: title, concept, genre, subgenre, mood, track count, names, durations, tempo range, instrumentation, direction, consistency settings. Shared palette, related harmony, consistent production, track variation, arc (intro, development, climax, ending), sequencing. Genre-appropriate structure (ambient continuity; dance energy arc). | TODO (plan overrides tempo/key_root/scale/meta exist, `187672a`) |
| 5.3 | 5.3 | Metadata on every release: title, album, artist or project id, genre, subgenre, duration, BPM, key, seed, preset, engine version, render config, master format, preview format, QA, date, source and licence references. Fabricate nothing. | PARTIAL: `app/core/metadata.py`, metadata.json per release, 5 tests (`187672a`); not in dashboard; old releases lack it |
| 5.4 | 5.4 | Presets: create, edit, duplicate, compare, save, export, import, version history, restore. Stable defaults protected. | TODO |
| 6.1 | 6.1 | Extensible genre system covering the priority lists (electronic, SA and African, other). Not just names in a dropdown. | TODO (research draft reports/overnight-research-2026-12-07/genre-research.md) |
| 6.2 | 6.2 | Genuine characteristics per genre (rhythm, drums, bass, groove, swing, harmony, melody, arrangement, instruments, sound design, mix, master), researched one by one. Afro-house, amapiano and gqom are distinct. | TODO (research draft only) |
| 6.3 | 6.3 | Matrix columns: Genre, Preset, Composition, Instrumentation, Demo, Technical QA, Listening approval. Statuses: Research, Experimental, Partial, Tested, Production-ready. No promotion on the owner's behalf. | TODO |
| 6.4 | 6.4 | Music quality: phrasing, progressions, motif development, countermelodies, bass, drums, interplay, dynamics, sound design, transitions, long-form variation. Not generic tracks under different names. | TODO |
| 6.5 | 17 | Amapiano: development and a demo. | TODO (`amapiano` preset exists in theory.PRESETS) |
| 7.1 | 7 | Noise and ambient: improve the noise colours and add useful profiles; underwater, rain, nature, study, sleep and focus ambience. Investigate the brown-noise loop boundary (seed 1, ratio 1.00). No clicks or pumping. Keep originals for A/B. Independent benchmark. | TODO |
| 8.1 | 8.1 | Dashboard design: typography, palette, spacing, layout, navigation, responsiveness, track cards, player, jobs, genres, presets, batch, album, library, diagnostics. Keep the elements the owner likes. No generic AI look (owner's CLAUDE.md). | TODO |
| 8.2 | 8.2 | Visuals: original or rights-cleared only (waveforms, spectrum, genre art, album previews, progress). Function before decoration. | TODO |
| 8.3 | 8.3 | UX: the user sees at once what is running, finished, failed and playing, where files are, how to cancel, create a track, create an album and compare versions. Responsive during renders (measured). | TODO |
| 9.1 | 9 | Voice research: current app licence, weight licence, commercial limits, Windows, CPU/GPU, RAM, singing, conversion, cloning, output rights. **Owner override: install the app and default weights for non-commercial testing.** Present the commercial decision exactly. | PARTIAL: research written; VoiceStudio venv built; weights not downloaded; not run |
| 10.1 | 10 | OSS research across composition, synthesis, MIDI, instruments, arrangement, mixing, mastering, analysis, long-form, streaming, QA, MIR, DAW. Check each candidate's repo, maintenance, licence, weight licence, commercial terms, dependencies, Windows, hardware, integration and benefit. Produce an integration ranking. Install nothing speculative. | PARTIAL: draft research-oss.md, not validated |
| 11.1 | 11 | Commercial research from official sources: Spotify and other distributors, SA and international payouts, payment methods, fees, commissions, annual fees, AI rules, synthetic voice, artwork, copyright, long-form, YouTube monetisation, eligibility (owner's age), creator requirements. Table: Distributor, AI policy, SA payouts, Fees, Requirements, Risks. Label verified, uncertain, outdated and recommendations. | PARTIAL: draft research-distributors.md, many claims UNVERIFIED |
| 12.1 | 12 | Backup: disk capacity, drives, tools, duplication, release and benchmark importance, temp and re-creatable files. Six-class classification. Manifest with checksums. Recommended approach. A verified backup only if a separate drive exists and it is safe. | DONE (inventory): 1,480 files, 27.74 GB, SHA-256 manifest, recommendation; `reports/backup-audit-2026-12-12.md`. No backup made (B3) |
| 13.1 | 13 | Obsidian: re-verify the counts. Add research, decisions, genre, instruments, experiments, benchmarks, licences, commercial, release workflow, improvements, status, roadmap. Real links; update the index; no duplicates; nothing outside AudioForge. Final note count and graph health. | TODO |
| 14.1 | 14 | Python audit (duplication, complexity, slow loops, memory, repeated scans, blocking, rendering, errors, process management, types, logging, tests, config duplication, hardcoded paths, dependencies). Incremental, profiled fixes, with a regression test for each. | DONE: ruff + stdlib scan; 3 fixes with a regression check; `reports/python-audit-2026-12-12.md` |
| 15.1 | 15 | Agents: inventory what really exists and works (subagents, OmniRoute, MCPs, skills). Use them for bounded tasks, validated by the main session. | DONE: `reports/agent-performance.md` 12 Dec inventory |
| 15.2 | 15 | Self-improvement loop, 11 steps: weakness, evidence, research, hypothesis, controlled experiment, baseline benchmark, multiple seeds, inspect output, record, promote or reject, rollback. No promotion for loudness, brightness or complexity alone. No self-grading. v1 stays stable. | TODO (app/core/improve.py exists) |
| 16.1 | 16 | Future features: research and rank (MIDI export, stems, DAW export, adaptive game music, SFX, restoration, extension, arrangement alternatives, tagging, classification, album consistency, transitions, batch mastering, preset sharing, reproducible projects, video soundtracks) by value, feasibility, hardware, licence, maintenance and quality. Mashup studio is a separate item. | DONE (engineering judgment, no market data): `reports/future-features-ranking-2026-12-12.md` |
| 17.1 | 17 | Follow the schedule as a guide: recovery; critical engineering; batch and album; music engine; dashboard; research; verification; handoff. Report overruns honestly. | NOT-DONE: 07:00 schedule missed; session idle 7 Dec 22:17 to 12 Dec |
| 19.1 | 19 | 07:00 report sections A–N: changes; what works (tests); what was generated (paths, formats, durations, QA); music quality (measured against needs listening); batch and album; dashboard (measured performance); genres; research; Obsidian; backup; tests (pass, fail, skip counts); git; owner decisions; remaining roadmap. | DONE: `OWNER_REPORT_2026-12-12.md` (sections A-N, 247 tests passed) |
| 19.2 | 19-20 | At handoff: verify commits, the dashboard and files; stop unsafe background jobs; keep the continuation record current. | DONE: HANDOFF_2026-12-12.md (`c06df69`) |

## 12 Dec 2026 PM: Complete Ecosystem mission (24 parts)

| ID | Part | Requirement | Status |
|---|---|---|---|
| E1 | 1 | Recover and inventory; tracker with ID, priority, status, dependencies, verification, evidence | DONE: `COMPLETION_TRACKER.md` |
| E2 | 2 | 21-module architecture, stable interfaces, incremental changes | DONE (map): `reports/architecture-map-2026-12-12.md`; mix stage + arrangement engine are gaps |
| E3 | 3 | Research, install and integrate free tools; 10-point check; integrations registry; no paid services | PARTIAL: FluidSynth + GeneralUser GS integrated and tested; `reports/integrations-registry.md`; GPU models and TTS blocked |
| E4 | 4 | Genre catalogue with specs and 7-status matrix | PARTIAL: matrix generated (`reports/genre-matrix-2026-12-12.md`); 28 of 48 genres not started; 0 human approved |
| E5 | 5 | Composition and arrangement intelligence, planner | PARTIAL: planner exists; no builds/drops engine |
| E6 | 6 | Instrument library and rights inventory | PARTIAL: GM SoundFont registered; release use waits on owner |
| E7 | 7 | Processing chain, per-genre mastering, QA thresholds | PARTIAL: profiles + gates exist (incl. mono correlation); no per-genre profiles, no mix stage |
| E8 | 8 | Long-form 30 min to 8 h+, checkpointing | PARTIAL: 8 h verified earlier; no resume (T8.2) |
| E9 | 9 | 17-step album workflow | PARTIAL: plan/render/export exist; loudness-consistency report missing (T9.2) |
| E10 | 10 | Production manager | PARTIAL: jobs + batch registry |
| E11 | 11 | Dashboard, all sections, browser-tested | PARTIAL: missing backup, integrations, metadata edit, search (T11.2) |
| E12 | 12 | Artwork, visualisers, video | DONE (existing): artwork + 3-mode audio-reactive MP4 |
| E13 | 13 | Backup: manifest, checksums, incremental, verify, restore, versions; never claim a backup that did not happen | DONE (tooling + drill); real backup BLOCKED: no second drive |
| E14 | 14 | Obsidian notes and links | DONE: new note, index link, VAULT OK 62 notes |
| E15 | 15 | Agent orchestration and controlled improvement loop | PARTIAL: inventory done; loop unchanged this session |
| E16 | 16 | Security audit | DONE: `reports/security-audit-2026-12-12.md`, 1 gap fixed |
| E17 | 17 | Commercial research from primary sources, labelled | PARTIAL: unchanged from morning report |
| E18 | 18 | Future capabilities | DONE (earlier): `reports/future-features-ranking-2026-12-12.md` |
| E19 | 19 | Hardware audit; no parallel heavy jobs | DONE: tracker header; one heavy job at a time held |
| E20 | 20 | 18-step end-to-end acceptance incl. reproduce-from-manifest and restore | PARTIAL: reproduce (diff 0.0) and restore drill done; no full 18-step run (render headroom low) |
| E21 | 21 | Discover, implement, test loop | DONE for this session's items |
| E22 | 22 | Master completion matrix, 20 systems | DONE: `COMPLETION_TRACKER.md` |
| E23 | 23 | Owner approval boundaries respected | DONE: no spend, upload, publish, merge, force-push or deletion |
| E24 | 24 | Checkpoints and 19-section final report | DONE: `OWNER_REPORT_2026-12-12-PM.md` |
