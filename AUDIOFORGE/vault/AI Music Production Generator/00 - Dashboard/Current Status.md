# Current Status (2026-12-04, Windows laptop)

- **Running locally now.** Built, tested and run on Thando's laptop (i5-1135G7, 7.7 GB RAM, no discrete GPU), not only in the cloud.
- Tests: **71/71 pass** locally: the 62 from the cloud plus 9 new ones. CI now runs AUDIOFORGE's suite too; before this, it only ran the `life` tests.
- Settings: **stable-3**. `ambient.thunder_peak_cap = 1.0` was promoted by the bounded improve loop: benchmark pass rate 0.8 → 1.0, score 94.68 → 107.93, held-out unchanged. Rollback: `config/history/stable-2.json`.
- Acceptance demo re-run locally: 5/5 release-ready, all **AWAITING_HUMAN_APPROVAL** (none approved, none published). 802 s wall.
- Dashboard: verified on this laptop. A job submitted through `/api/jobs` produced a release in 22 s.
- Underwater preset: 25 Hz low cut promoted (sub-20 Hz energy 12 % → 1.6 %). A "detailed" variant is waiting for your listening decision.
- Fixed this session: `run.ps1` picked the 3.15 alpha; the dashboard start check was too short; UTF-8 file writes crashed on Windows.
- New tool: `python -m app.audio.audio_audit FILE` (codec, spectrum, stereo, mono, repetition). See [[Benchmark Results]] and `reports/audio-audit/SUMMARY.md`.
- OmniRoute: 11 providers connected, **0 verified free**, none used. Even explicit calls can make a paid emergency hop; 5 candidate free routes wait on your billing confirmation.
- 2026-12-05: dashboard hardened against cross-site requests and path traversal; research re-verified (UNVERIFIED 50 → 27); distributor AI rules checked (avoid CD Baby); music `air_db` A/B ready for listening; ACE-Step 1.5 assessed (MIT, not downloaded: RAM).
- This folder is mirrored to `C:\Users\thand\Obsidian\ThandoVault\40-Projects\AI Music Production Generator`. The repo copy is the source of truth: the improve loop writes here.
- Spend: **R0**.
