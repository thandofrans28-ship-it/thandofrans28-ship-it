---
tags: [audioforge, audit, backup, roadmap]
updated: 2026-12-12
---

# Engineering Audit 2026-12-12

Three audits from the 12 Dec session. Full reports are in the repository under `reports/`.

## Backup inventory (no backup made)
`reports/backup-audit-2026-12-12.md`. 1,480 generated files, 27.74 GB, SHA-256 checksummed by `scripts/backup_manifest.py` (manifest stays local in `logs/backup/`).
- Must keep: owner files + masters, about 9.7 GB. Worth keeping: benchmark evidence, 10.5 GB. Skip: previews, video, stems and scratch (re-made in minutes).
- 0.96 GB of duplicates, mostly the superseded pad-bug demo copies. Nothing deleted.
- Where the backup goes is Thando's decision (B3). See [[Release Checklist]].

## Python audit
`reports/python-audit-2026-12-12.md`. ruff (via `uvx`, not installed) plus a stdlib scan.
- Fixed: double library scan per dashboard poll; `ffprobe` with no timeout in the audio audit; 5 unused imports.
- Checked and left alone: 10 `subprocess.run` calls that already read the return code, 13 `zip()` without `strict`, 5 long but linear functions.
- No swallowed exceptions, no hardcoded absolute paths.

## Future features
`reports/future-features-ranking-2026-12-12.md`. Engineering judgment, not market research.
1. Reproducible projects (re-render from a manifest's seed + commit, check the hash). Next to build.
2. Album consistency changes: only after Thando listens to the test album.
3. Gapless/crossfade album export; batch mastering to a loudness target.
Voice TTS in releases is blocked: OmniVoice weights are non-commercial. See [[Voice Research]].

Related: [[Batch and Album Production]], [[Benchmark Results]], [[Agent Architecture]].

## Learning pass (GitHub, 12 Dec)
One developer-index search for comparable open-source generators. Read from the search excerpts only; nothing cloned or installed.
- `cmdenis/Self-Making-Album` (numpy/scipy, whole-album generator): same 4-stage split as AudioForge (meta → notes → sound design → render). Its open problem, "tonal and timbral cohesion across a song", is the same question the album planner raises. No code to take.
- `rdpoor/pygmu`: profiles with `cProfile` and a small analyser script. AudioForge already profiled the movement render that way (1.64× speed-up).
- numpy `SeedSequence.spawn` gives independent child streams per track. AudioForge's album seeds (`seed*100 + track`) are already distinct for up to 99 tracks (batches cap at 50), so no change.
Result: nothing worth adopting today. YouTube was not searched this session: the open questions (does the album sound samey, are the demos good) need Thando's ears, not a tutorial.
