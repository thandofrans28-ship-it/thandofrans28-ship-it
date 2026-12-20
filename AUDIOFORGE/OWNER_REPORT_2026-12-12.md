# AUDIOFORGE owner report — 12 Dec 2026

For Thando. Written by the Claude Code session that ran on 12 Dec 2026 from the 12 Dec handoff.
Everything below was measured or read in this session. **Nobody listened to any audio.** Technical QA passing is not musical approval.

## A. What changed

| Area | Change | Evidence |
|---|---|---|
| Library | Cancelled renders no longer appear as tracks (5 were listed). Files are kept; the dashboard shows "N hidden" | `test_cancelled_render_stays_out_of_the_library`; live: 52 listed, 5 hidden |
| Batch / album (P1) | New `app/core/batch.py`: batches of up to 50 briefs, album planner (shared scale, tempo and key arc, track numbers), cancel one or all, export (`playlist.m3u8`, `tracks.csv`, `metadata.json`) | 8 tests in `tests/test_batch_presets.py`; one live album rendered (section E) |
| Presets (P1) | New `app/core/user_presets.py`: save, version, compare, restore, duplicate. Built-ins are read-only. Stored in git-ignored `config/user-presets/` | Tests + live API check (save v1, v2, compare, restore to v3, "brown" refused) |
| Dashboard | New Batch tab (album form, seed batch, presets table, batch list with cancel and export); metadata line on library rows; one library scan per poll instead of two | Live in the browser pane; regression check in `test_dashboard_endpoints_and_stop` |
| Amapiano | Groove test pinned (kick on every beat, 8 shaker hits, ≥80 % of bass onsets off the beat over 30 seeds; minimum measured 0.85). Status now "Tested" | `test_amapiano_log_drum_bass_sits_off_the_beat` |
| Speed | Whole long-form movement: 102.0 s → 62.2 s (1.64×), output identical to 1.56e-12 | `logs/bench-movement-2026-12-12.json` |
| Python audit | ffprobe timeout added; 5 unused imports removed | `reports/python-audit-2026-12-12.md` |
| New scripts | `cancel_live.py`, `bench_movement.py`, `loop_join_null.py`, `backup_manifest.py` | Each ran; outputs below |

## B. What works (with tests)

See section K for the full run. New today: library cancel filter, batch/album/presets (8), amapiano groove, dashboard library counts.

## C. What was generated today

| Release folder | What | Tempo / key | Length | QA |
|---|---|---|---:|---|
| `releases/music-20261212-090918-s1201` | Test Album 1212, track 1 (ambient) | 62.4 / E major | 33.3 s | passed |
| `releases/music-20261212-091019-s1202` | track 2 | 76.0 / F# major | 27.8 s | passed |
| `releases/music-20261212-091121-s1203` | track 3 | 62.4 / E major | 33.3 s | passed |
| `releases/music-20261212-091740-s1` | Amapiano demo seed 1 | 112 / Ab minor | 71.1 s | passed |
| `releases/music-20261212-091909-s2` | Amapiano demo seed 2 | 112 / Eb dorian | 71.1 s | passed |
| `releases/music-20261212-092000-s3` | Amapiano demo seed 3 | 110 / Eb dorian | 63.6 s | passed |

Each has WAV master, MP3, MIDI, stems, artwork, spectrogram; the album tracks also have MP4. All await your approval.
Album tracks ran 28–33 s against a 20 s target: the engine rounds to whole phrases. Tracks 1 and 3 share tempo and key by design (the arc starts and ends at home) but are different audio (different seeds and hashes).

## D. Music quality

Measured only. The amapiano groove numbers say the rhythm is where the genre puts it; they do not say it sounds good.
OmniRoute's Gemini second opinion on the album planner: one scale across an album can sound samey, and a linear tempo ramp is mechanical. Recorded as a hypothesis, not acted on. **Your ears decide.**

## E. Batch and album

Live test: album "Test Album 1212" (3 tracks, ambient, seed 12) queued from the dashboard, fed one job at a time by the batch feeder, all 3 rendered and passed QA, export written. Cancel one / cancel all work (tests). Limits: 50 items per batch; heavy renders still run one at a time (7.7 GB RAM).

## F. Dashboard (measured)

- Playback acceptance runs 5–7: 48/48 starts and seeks worked, 0 watchdog restarts. The 7 Dec slow starts did not reproduce. `reports/playback-acceptance-2026-12-12.md`
- Not tested: a minimised or hidden tab (the browser pane always reports visible). Needs you, in your own browser.
- Cancel latency (`reports/cancel-live-2026-12-12.md`): queued 0.04 s, running 0.35 s, long-form 0.33 s, during QA 1.73 s. The encoding stage was not hit.

## G. Genres

Amapiano now meets the "Tested" rule (groove test + 3 demos). No genre is "Production-ready": that needs your listening.
Brown-noise loop: join is sample-continuous; the null test put seed 1's join at the 98th percentile of interior steps. Small, unexplained, not changed. `reports/noise-loop-join-2026-12-12.md`

## H. Research (checked at the official page)

`reports/overnight-research-2026-12-07/VERIFICATION-distributors-2026-12-12.md` and `VERIFICATION-voice-2026-12-12.md`.
- TuneCore: 13+ with guardian consent. RouteNote: accepts some AI content with extra review (not delivered to Amazon, its Korean partner stores or "Content Recognition" stores). Amuse: 18 (under 18 needs guardian consent on request), at most 10 AI releases per rolling 7 days.
- Spotify AI credits are a beta; YouTube requires disclosure of realistic altered or synthetic content, and lists AI-generated music.
- The 7 Dec draft called the UMG v DistroKid suit "not corroborated"; it was filed 15 Sep 2026 (Variety; allegations only). Ditto's categories contradicted the draft.
- DistroKid help page: behind a Cloudflare bot check. Not bypassed; still unverified.
- Voice: VoiceStudio is AGPL-3.0; its default model OmniVoice has **CC-BY-NC weights: no commercial use**. Analytics off by default; `OMNIVOICE_ANALYTICS_DISABLED=1` set anyway.
- Voice test status: see section N.

## I. Obsidian

New notes: `Source Verification 2026-12-12`, `Batch and Album Production`, `Engineering Audit 2026-12-12`; index and `Benchmark Results` updated. `scripts/vault_check.py --sync`: **VAULT OK**, 61 notes, no stale mirrors, no unknown commits.

## J. Backup

**No backup was made.** Inventory only: 1,480 files, 27.74 GB, SHA-256 each. Must keep about 9.7 GB (owner files + masters). `reports/backup-audit-2026-12-12.md`. Where it goes is your call (B3).

## K. Tests

Full local run, 12 Dec 09:39–09:47 SAST (`pytest -q`, log `logs/pytest-2026-12-12.out`): **247 passed, 0 failed, 0 skipped** (237 at the 12 Dec handoff + 10 new today). Exit code 0. The TTS model download ran in parallel, so the time is not a benchmark.

## L. Git

Branch `claude/audioforge-local-recovery`, pushed after each verified piece. Not merged. PR #6 and PR #7 untouched. No force-push.
Commits today: `bb2b339` (task log), `ccf0e13` (library, batch, presets, acceptance), `62a72ea` (research verification), `63d93d7` (amapiano, speed, loop join), then the audits and this report.

## M. Decisions only you can make

1. **B1 Listen**: Test Album 1212 (3 tracks), the 3 amapiano demos, the 18 genre demos, the 7 Dec A/B pack. Nothing gets promoted without this.
2. **B2** Blind listening pack scores (`benchmarks/runs/listening-pack-2026-12-06/sheet.md`).
3. **B3** Backup location (≈9.7 GB minimum).
4. **B4** Voice: OmniVoice is non-commercial. Keep it as a local toy, or pick a commercially licensed model later.
5. **B5** Distributor: DistroKid's page still needs checking in your own browser.
6. Playback in a minimised tab, in your browser.

## N. Remaining roadmap and honest gaps

- Next build: reproducible projects (re-render from a manifest's seed + commit, check the hash). `reports/future-features-ranking-2026-12-12.md`
- Album planner changes wait for your listening.
- Self-improvement loop (15.2) not run this session.
- Memory per render not profiled.
- Voice TTS test (P5): first attempt failed. The 2.4 GB OmniVoice weight download aborted after 31 min at about 0.4 MB/s (Hugging Face xet CDN: "error decoding response body", retries exhausted; `logs/voicestudio-tts-2026-12-12.log`). A retry over plain HTTP (`HF_HUB_DISABLE_XET=1`, 09:58–10:50) also failed: the server closed the connection at 392 MB of 2,450 MB, then reads timed out (`logs/voicestudio-tts-2026-12-12-retry.log`). Cause: the connection, not the code. **No TTS has run.** Stopped after two attempts; retry on a faster, stable connection (the download resumes from scratch each time). No voice was recorded; the test uses no voice sample.
